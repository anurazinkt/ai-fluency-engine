"""Measure how well the checker separates real citations from invented ones.

Builds a test set from the index itself:
  real     - real cases, cited with their real party names
  invented - real-looking case numbers that do not exist in the records
  swapped  - real case numbers paired with another case's party names

Usage:  python scripts/evaluate.py --n 500
"""
import argparse
import random
import sqlite3
from pathlib import Path

from hccheck.checker import check_text
from hccheck.config import index_path
from hccheck.index import Index
from hccheck.names import tokens

LONG = {"WP": "Writ Petition", "BA": "Bail Application", "FA": "First Appeal", "SA": "Second Appeal",
        "ABA": "Anticipatory Bail Application", "AO": "Appeal from Order"}
FORMATS = ["{long} No. {n} of {y}", "{code} No. {n} of {y}", "{code}/{n}/{y}", "{dotted} No. {n}/{y}"]


def short(name: str, rng) -> str:
    words = [w for w in name.title().split() if w.upper() in tokens(name)]
    return " ".join(words[: rng.choice([2, 3])]) or name.title()


def cite(row, rng, pet=None, res=None):
    fmt = rng.choice(FORMATS)
    code = row["ctype"]
    number = fmt.format(long=LONG[code], code=code, dotted=".".join(code) + ".", n=row["cno"], y=row["cyear"])
    p, r = short(pet or row["petitioner"], rng), short(res or row["respondent"], rng)
    return f"Reliance is placed on {p} v. {r}, {number}, where the Court considered the issue."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    db = index_path()
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(
        "SELECT * FROM orders WHERE ctype IN ({}) AND length(petitioner) > 3 AND length(respondent) > 3 "
        "ORDER BY random() LIMIT ?".format(",".join("?" * len(LONG))), (*LONG, args.n * 2))]
    rows = [r for r in rows if tokens(r["petitioner"])][: args.n]
    index = Index(db)

    cases = []
    for r in rows:
        cases.append(("real", cite(r, rng)))
    for r in rows:
        fake = dict(r, cno=r["cno"] + rng.randint(30000, 90000))
        cases.append(("invented", cite(fake, rng)))
    for r, other in zip(rows, rows[1:] + rows[:1]):
        if tokens(r["petitioner"]) & tokens(other["petitioner"]):
            continue
        cases.append(("swapped", cite(r, rng, other["petitioner"], other["respondent"])))

    flagged = {"not_found", "party_mismatch"}
    stats = {}
    for label, text in cases:
        res = check_text(text, index, "lite")
        verdict = res[0].verdict if res else "missed"
        s = stats.setdefault(label, {"n": 0, "flagged": 0, "missed": 0})
        s["n"] += 1
        s["flagged"] += verdict in flagged
        s["missed"] += verdict == "missed"
    print(f"Index: {db}  |  {index.court_name()} {index.min_year}-{index.max_year}")
    for label, s in stats.items():
        print(f"{label:9s} n={s['n']:4d}  flagged={s['flagged'] / s['n']:6.1%}  citation not detected={s['missed']}")
    bad = stats["invented"]["flagged"] + stats.get("swapped", {"flagged": 0})["flagged"]
    total_bad = stats["invented"]["n"] + stats.get("swapped", {"n": 0})["n"]
    print(f"\nCatch rate on bad citations: {bad / total_bad:.1%}")
    print(f"False alarms on real citations: {stats['real']['flagged'] / stats['real']['n']:.1%}")


if __name__ == "__main__":
    main()
