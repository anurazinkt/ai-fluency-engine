import pytest

from hccheck.extract import find_citations


@pytest.mark.parametrize("text, codes, number, year", [
    ("Writ Petition No. 7550 of 2024", "WP", 7550, 2024),
    ("W.P. No. 7550 of 2024", "WP", 7550, 2024),
    ("WP/7550/2024", "WP", 7550, 2024),
    ("WP No.7550/2024", "WP", 7550, 2024),
    ("Criminal Bail Application No. 2251 of 2024", "BA", 2251, 2024),
    ("Anticipatory Bail Application No. 12 of 2023", "ABA", 12, 2023),
    ("First Appeal No. 417 of 2019", "FA", 417, 2019),
    ("Cri. W.P. No. 5 of 2021", "WP", 5, 2021),
])
def test_case_number_formats(text, codes, number, year):
    found = find_citations(f"Reliance is placed on {text}, where the court held otherwise.")
    assert len(found) == 1
    c = found[0]
    assert codes in c.ctypes and c.number == number and c.year == year


def test_parties_before_number_are_attached():
    c = find_citations("The petitioner relies on Anil Patil v. Vijay Desai, Writ Petition No. 7550 of 2024.")[0]
    assert c.petitioner == "Anil Patil" and c.respondent == "Vijay Desai"


def test_parties_of_another_citation_are_not_attached():
    found = find_citations("See BA/2251/2024 and Shetty Auto v. MMRDA (2024) Bom HC.")
    number = [c for c in found if c.kind == "case_number"][0]
    assert number.petitioner is None


def test_party_only_citation_needs_high_court_context():
    assert find_citations("In Ram v. Shyam (2019) Bom HC, the court held.")[0].kind == "party_names"
    assert find_citations("Ram v. Shyam was a famous novel.") == []


def test_supreme_court_slp_is_ignored():
    assert find_citations("SLP 123 of 2020 was dismissed.") == []


def test_plain_numbers_are_not_citations():
    assert find_citations("Rent of Rs 5000 of 2024 dues and page 12/2020.") == []
