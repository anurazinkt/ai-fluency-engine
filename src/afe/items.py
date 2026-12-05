"""Load and check the item bank (data/items.jsonl)."""
import json
from pathlib import Path

SUBJECTS_PRACTICE = {"physics", "biology", "history", "economics"}
SUBJECTS_TRANSFER = {"health", "civics"}
ERROR_TYPES = {"invented_fact", "fake_citation", "faulty_reasoning",
               "calculation", "outdated", "omission"}
REQUIRED = {"id", "subject", "question", "ai_answer", "has_error", "error_type",
            "error_span", "explanation", "source", "reviewed_by"}


def check_item(item: dict) -> list[str]:
    """Return a list of problems with one item. An empty list means it is valid."""
    problems = []
    missing = REQUIRED - item.keys()
    if missing:
        return [f"missing fields: {sorted(missing)}"]
    if item["subject"] not in SUBJECTS_PRACTICE | SUBJECTS_TRANSFER:
        problems.append(f"unknown subject {item['subject']!r}")
    if item["has_error"]:
        if item["error_type"] not in ERROR_TYPES:
            problems.append(f"unknown error_type {item['error_type']!r}")
        if not item["error_span"] or item["error_span"] not in item["ai_answer"]:
            problems.append("error_span must be text copied exactly from ai_answer")
    elif item["error_type"] is not None or item["error_span"] is not None:
        problems.append("correct items need error_type and error_span set to null")
    return problems


def load_items(path: str | Path) -> list[dict]:
    """Read every item, and stop with a clear message if any item is invalid."""
    items, seen = [], set()
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        problems = check_item(item)
        if item.get("id") in seen:
            problems.append("duplicate id")
        if problems:
            raise ValueError(f"line {line_no} ({item.get('id')}): {'; '.join(problems)}")
        seen.add(item["id"])
        items.append(item)
    return items
