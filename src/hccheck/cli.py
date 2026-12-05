"""Command-line tool.

    hccheck build --court 27_1 --years 2018-2025   download records and build the index
    hccheck check draft.txt                        check the citations in a file
    hccheck serve                                  start the web page and API
"""
import argparse
import json
import sys
from pathlib import Path

from .checker import check_text, summary
from .config import MODES, default_mode, index_path

ICONS = {"verified": "OK  ", "found": "OK? ", "party_mismatch": "WARN", "not_found": "FAKE?",
         "not_checkable": "----"}


def _years(value: str) -> list[int]:
    if "-" in value:
        a, b = value.split("-", 1)
        return list(range(int(a), int(b) + 1))
    return [int(y) for y in value.split(",")]


def cmd_build(args) -> int:
    from .download import download_metadata
    from .index import build_index

    raw = Path(args.data_dir)
    print(f"Downloading court {args.court}, decision years {args.years} ...")
    files = download_metadata(args.court, _years(args.years), raw)
    if not files:
        print("Nothing downloaded. Check the court code and years.")
        return 1
    build_index(files, Path(args.index))
    return 0


def cmd_check(args) -> int:
    from .index import Index

    index = Index(Path(args.index))
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    results = check_text(text, index, args.mode)
    if args.json:
        print(json.dumps({"summary": summary(results), "results": [r.to_dict() for r in results]},
                         indent=2, ensure_ascii=False))
        return 0
    if not results:
        print("No High Court case citations found.")
        return 0
    for r in results:
        print(f"[{ICONS[r.verdict]}] {r.citation}")
        print(f"        {r.message}")
        if r.matched_title:
            print(f"        Record: {r.matched_title} | {r.bench} | {r.decision_date} | CNR {r.cnr}")
    s = summary(results)
    print(f"\n{s['citations']} citation(s) checked, {s['flagged']} flagged.")
    return 0


def cmd_serve(args) -> int:
    import uvicorn

    from .api import create_app

    uvicorn.run(create_app(Path(args.index)), host=args.host, port=args.port)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="hccheck", description="High Court citation checker")
    parser.add_argument("--index", default=str(index_path()), help="path of the SQLite index")
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="download court records and build the index")
    b.add_argument("--court", default="27_1", help="court code, e.g. 27_1 for Bombay")
    b.add_argument("--years", default="2018-2025", help="decision years, e.g. 2018-2025")
    b.add_argument("--data-dir", default=str(Path("data") / "raw"))
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("check", help="check the citations in a text file ('-' for stdin)")
    c.add_argument("file")
    c.add_argument("--mode", choices=MODES, default=None, help=f"default: {default_mode()}")
    c.add_argument("--json", action="store_true", help="print JSON")
    c.set_defaults(func=cmd_check)

    s = sub.add_parser("serve", help="start the web page and API")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.set_defaults(func=cmd_serve)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as e:
        print(e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
