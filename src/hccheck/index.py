"""Build and search a local SQLite index of High Court cases."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

TITLE_RE = re.compile(r"^([A-Z][A-Z.]*)/(\d+)/(\d{4}) of (.*?) (?:VS\.?|Vs\.?|vs\.?|VERSUS|Versus|V/S)\s*(.*)$")

COURT_NAMES = {"27_1": "Bombay High Court"}

BENCH_FOLDERS = {"newas": "Mumbai (Appellate Side)", "newos": "Mumbai (Original Side)",
                 "newos_spl": "Mumbai (Original Side)", "hcaurdb": "Aurangabad", "hcbgoa": "Goa",
                 "kolhcdb": "Kolhapur", "testcase": "Nagpur"}

BENCH_WORDS = {"AURANGABAD": "Aurangabad", "NAGPUR": "Nagpur", "GOA": "Goa", "KOLHAPUR": "Kolhapur"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    court TEXT, bench TEXT, ctype TEXT, cno INTEGER, cyear INTEGER,
    petitioner TEXT, respondent TEXT, title TEXT, judge TEXT, decision_date TEXT, cnr TEXT
);
CREATE INDEX IF NOT EXISTS orders_case ON orders (ctype, cno, cyear);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS parties USING fts5(petitioner, respondent, content='orders');
"""


def parse_title(title: str | None):
    """Split 'WP/7550/2024 of A Vs B' into (type, number, year, petitioner, respondent)."""
    if not isinstance(title, str):
        return None
    m = TITLE_RE.match(title.strip())
    if not m:
        return None
    ctype, cno, cyear, pet, res = m.groups()
    return ctype.replace(".", ""), int(cno), int(cyear), pet.strip(), res.strip()


def _bench(path: Path, description) -> str:
    text = description[:300].upper() if isinstance(description, str) else ""
    for word, label in BENCH_WORDS.items():
        if word in text:
            return label
    folder = next((p for p in path.parts if p.startswith("bench=")), "bench=unknown")
    folder = folder.split("=", 1)[1]
    return BENCH_FOLDERS.get(folder, folder)


def _court(path: Path) -> str:
    folder = next((p for p in path.parts if p.startswith("court=")), "court=unknown")
    return folder.split("=", 1)[1]


def _year(path: Path) -> int | None:
    folder = next((p for p in path.parts if p.startswith("year=")), None)
    return int(folder.split("=", 1)[1]) if folder else None


def build_index(parquet_files: list[Path], db_path: Path, log=print) -> int:
    """Read the downloaded Parquet files and write the SQLite index. Returns rows written."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA)
    wanted = ["title", "judge", "decision_date", "cnr", "description"]
    total, courts, years = 0, set(), set()
    for path in parquet_files:
        import pyarrow.parquet as pq

        cols = [c for c in wanted if c in pq.read_schema(path).names]
        df = pd.read_parquet(path, columns=cols)
        rows = []
        court = _court(path)
        for rec in df.itertuples(index=False):
            rec = rec._asdict()
            parsed = parse_title(rec.get("title"))
            if not parsed:
                continue
            ctype, cno, cyear, pet, res = parsed
            date = rec.get("decision_date")
            rows.append((court, _bench(path, rec.get("description")), ctype, cno, cyear, pet, res,
                         rec["title"], rec.get("judge"), str(date)[:10] if pd.notna(date) else None,
                         rec.get("cnr")))
        con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
        total += len(rows)
        courts.add(court)
        if _year(path):
            years.add(_year(path))
    con.execute("INSERT INTO parties(parties) VALUES ('rebuild')")
    meta = {"courts": ",".join(sorted(courts)),
            "min_year": str(min(years)) if years else "", "max_year": str(max(years)) if years else ""}
    con.executemany("INSERT OR REPLACE INTO meta VALUES (?,?)", meta.items())
    con.commit()
    con.close()
    log(f"Indexed {total:,} court orders into {db_path}")
    return total


class Index:
    """Read-only access to a built index."""

    def __init__(self, db_path: Path):
        if not Path(db_path).exists():
            raise FileNotFoundError(
                f"No index at {db_path}. Build one first:  hccheck build --court 27_1 --years 2018-2025")
        self.con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        meta = dict(self.con.execute("SELECT key, value FROM meta").fetchall())
        self.courts = [c for c in meta.get("courts", "").split(",") if c]
        self.min_year = int(meta["min_year"]) if meta.get("min_year") else None
        self.max_year = int(meta["max_year"]) if meta.get("max_year") else None

    def find_case(self, ctypes: list[str], cno: int, cyear: int) -> list[dict]:
        marks = ",".join("?" * len(ctypes))
        sql = (f"SELECT * FROM orders WHERE ctype IN ({marks}) AND cno = ? AND cyear = ? "
               "ORDER BY decision_date DESC")
        return [dict(r) for r in self.con.execute(sql, (*ctypes, cno, cyear))]

    def search_parties(self, words: list[str], limit: int = 20) -> list[dict]:
        if not words:
            return []
        query = " AND ".join(f'"{w}"' for w in words)
        sql = ("SELECT orders.* FROM parties JOIN orders ON orders.rowid = parties.rowid "
               "WHERE parties MATCH ? LIMIT ?")
        return [dict(r) for r in self.con.execute(sql, (query, limit))]

    def court_name(self) -> str:
        return ", ".join(COURT_NAMES.get(c, f"court {c}") for c in self.courts) or "no court"
