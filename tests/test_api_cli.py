import json

from fastapi.testclient import TestClient

from hccheck import cli, config
from hccheck.api import create_app
from hccheck.download import list_keys


def test_api(index):
    client = TestClient(create_app(index.con.execute("PRAGMA database_list").fetchone()[2]))
    assert client.get("/v1/health").json()["courts"] == "Bombay High Court"
    assert "Citation Checker" in client.get("/").text
    data = client.post("/v1/check", json={"text": "W.P. No. 99999 of 2024", "mode": "lite"}).json()
    assert data["summary"]["flagged"] == 1
    assert client.post("/v1/check", json={"text": "x", "mode": "bad"}).status_code == 422


def test_cli_check(index, tmp_path, capsys):
    draft = tmp_path / "draft.txt"
    draft.write_text("See W.P. No. 99999 of 2024.", encoding="utf-8")
    db = index.con.execute("PRAGMA database_list").fetchone()[2]
    assert cli.main(["--index", db, "check", str(draft), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["summary"]["flagged"] == 1


def test_cli_missing_index(tmp_path, capsys):
    assert cli.main(["--index", str(tmp_path / "none.sqlite"), "check", "-"]) == 1
    assert "hccheck build" in capsys.readouterr().out


def test_mode_order(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("HCCHECK_MODE", raising=False)
    assert config.default_mode() == "lite"
    (tmp_path / "hccheck.config.json").write_text('{"defaultMode": "full"}')
    assert config.default_mode() == "full"
    monkeypatch.setenv("HCCHECK_MODE", "off")
    assert config.default_mode() == "off"


def test_list_keys_parses_s3_listing(monkeypatch):
    xml = (b'<?xml version="1.0"?><ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
           b"<Contents><Key>a.parquet</Key></Contents><Contents><Key>b.parquet</Key></Contents>"
           b"<IsTruncated>false</IsTruncated></ListBucketResult>")

    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return xml

    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: Resp())
    assert list_keys("x/") == ["a.parquet", "b.parquet"]


def test_security_headers_and_no_open_cors(index):
    client = TestClient(create_app(index.con.execute("PRAGMA database_list").fetchone()[2]))
    page = client.get("/", headers={"Origin": "https://evil.example"})
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    assert page.headers["x-content-type-options"] == "nosniff"
    res = client.post("/v1/check", json={"text": "x"}, headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in res.headers
