from pathlib import Path

import pytest

from afe.items import check_item, load_items

BANK = Path(__file__).parent.parent / "data" / "items.jsonl"


def test_item_bank_is_valid():
    assert len(load_items(BANK)) >= 1


def test_error_span_must_appear_in_answer():
    item = {"id": "x", "domain": "finance", "question": "q", "source_text": None, "ai_answer": "abc",
            "has_error": True, "error_type": "calculation", "error_span": "zzz",
            "explanation": "e", "source": "s", "reviewed_by": []}
    assert check_item(item)


def test_correct_item_must_not_have_error_type():
    item = {"id": "x", "domain": "general", "question": "q", "source_text": None, "ai_answer": "abc",
            "has_error": False, "error_type": "calculation", "error_span": None,
            "explanation": "e", "source": "s", "reviewed_by": []}
    assert check_item(item)
