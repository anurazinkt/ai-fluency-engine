from hccheck.checker import check_text, summary
from hccheck.index import parse_title


def verdicts(text, index, mode="full"):
    return [r.verdict for r in check_text(text, index, mode)]


def test_parse_title():
    assert parse_title("WP/7550/2024 of A B VS C D") == ("WP", 7550, 2024, "A B", "C D")
    assert parse_title("BA/1/2020 of X Vs Y")[3:] == ("X", "Y")
    assert parse_title("garbage") is None
    assert parse_title(None) is None


def test_real_case_with_matching_parties(index):
    assert verdicts("Anil Patil v. Vijay Desai, Writ Petition No. 7550 of 2024", index) == ["verified"]


def test_real_case_number_without_parties(index):
    assert verdicts("See W.P. No. 7550 of 2024.", index) == ["found"]


def test_invented_case_number(index):
    assert verdicts("See W.P. No. 99999 of 2024.", index) == ["not_found"]


def test_wrong_parties(index):
    assert verdicts("Ramesh Kumar v. State of Maharashtra, Bail Application No. 2251 of 2024", index) == ["party_mismatch"]


def test_same_number_in_two_benches(index):
    text = "Mohan Kulkarni v. State of Maharashtra, Bail Application No. 2251 of 2024"
    r = check_text(text, index, "full")[0]
    assert r.verdict == "verified" and r.bench == "Aurangabad"


def test_swapped_sides_still_match(index):
    assert verdicts("Vijay Desai v. Anil Patil, WP/7550/2024", index) == ["verified"]


def test_future_year_is_not_checkable(index):
    assert verdicts("WP No. 1 of 2031", index) == ["not_checkable"]


def test_party_only_citation(index):
    assert verdicts("Shetty Auto Enterprises v. Mumbai Metropolitan Region Development Authority (2024) Bom HC", index) == ["verified"]


def test_lite_mode_skips_party_only(index):
    assert verdicts("Shetty Auto Enterprises v. Mumbai Metropolitan Region (2024) Bom HC", index, "lite") == []


def test_off_mode(index):
    assert check_text("W.P. No. 99999 of 2024", index, "off") == []


def test_summary_counts(index):
    s = summary(check_text("W.P. No. 99999 of 2024 and W.P. No. 7550 of 2024", index, "lite"))
    assert s == {"citations": 2, "flagged": 1, "by_verdict": {"not_found": 1, "found": 1}}
