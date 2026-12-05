import pandas as pd
import pytest

from hccheck.index import Index, build_index

ROWS = [
    ("WP/7550/2024 of ANIL KUMAR PATIL VS VIJAY RAO DESAI AND ORS", "HON'BLE MS. JUSTICE GAURI GODSE",
     "2025-06-19", "HCBM010586842023", "IN THE HIGH COURT OF JUDICATURE AT BOMBAY", "newas"),
    ("BA/2251/2024 of SUNIL GANESH JOSHI VS STATE OF MAHARASHTRA", "HON'BLE SHRI JUSTICE A",
     "2024-08-01", "HCBM010000012024", "IN THE HIGH COURT OF JUDICATURE AT BOMBAY", "newas"),
    ("BA/2251/2024 of MOHAN DATTA KULKARNI AND OTHERS Vs THE STATE OF MAHARASHTRA AND ANOTHER",
     "HON'BLE SHRI JUSTICE B", "2025-01-23", "HCBM030462352024",
     "IN THE HIGH COURT OF JUDICATURE AT BOMBAY BENCH AT AURANGABAD", "hcaurdb"),
    ("WP/2874/2024 of SHETTY AUTO ENTERPRISES VS MUMBAI METROPOLITAN REGION DEVELOPMENT AUTHORITY",
     "HON'BLE SHRI JUSTICE C", "2024-10-11", "HCBM020153452023", "COURT OF JUDICATURE AT BOMBAY", "newos"),
    ("FA/417/2019 of RAMDAS KESHAV NAIK VS THE STATE OF MAHARASHTRA THROUGH COLLECTOR",
     "HON'BLE SHRI JUSTICE D", "2024-04-26", "HCBM040326592019",
     "IN THE HIGH COURT OF JUDICATURE AT BOMBAY NAGPUR BENCH : NAGPUR", "testcase"),
    ("not a normal title", None, "2024-01-01", "X", None, "newas"),
]


@pytest.fixture(scope="session")
def index(tmp_path_factory):
    root = tmp_path_factory.mktemp("raw")
    files = []
    for bench in sorted({r[5] for r in ROWS}):
        rows = [r for r in ROWS if r[5] == bench]
        df = pd.DataFrame({"title": [r[0] for r in rows], "judge": [r[1] for r in rows],
                           "decision_date": pd.to_datetime([r[2] for r in rows]),
                           "cnr": [r[3] for r in rows], "description": [r[4] for r in rows]})
        for year in (2024, 2025):
            path = root / f"metadata/parquet/year={year}/court=27_1/bench={bench}/metadata.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            part = df[df.decision_date.dt.year == year]
            part.to_parquet(path)
            files.append(path)
    db = root / "test.sqlite"
    build_index(files, db, log=lambda *_: None)
    return Index(db)
