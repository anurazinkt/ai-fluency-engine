"""Check each citation in a text against the index and give a verdict."""
from dataclasses import asdict, dataclass

from .config import default_mode
from .extract import Citation, find_citations
from .index import Index
from .names import parties_match, tokens

# Verdicts, from best to worst.
VERIFIED = "verified"                # case exists and the party names match
FOUND = "found"                      # case number exists; no party names given to compare
PARTY_MISMATCH = "party_mismatch"    # case number exists, but for different parties
NOT_FOUND = "not_found"              # no such case in the indexed years: likely invented
NOT_CHECKABLE = "not_checkable"      # outside what the index covers; check by hand

MESSAGES = {
    VERIFIED: "Case found and the party names match.",
    FOUND: "Case number found. No party names were given to compare.",
    PARTY_MISMATCH: "This case number exists, but for different parties. Possibly a wrong or invented citation.",
    NOT_FOUND: "No case with this number was found in the court records. Possibly invented.",
    NOT_CHECKABLE: "Outside the records this checker covers. Check it by hand.",
}


@dataclass
class Result:
    citation: str
    start: int
    end: int
    verdict: str
    message: str
    case_type: str | None = None
    case_number: int | None = None
    case_year: int | None = None
    cited_parties: str | None = None
    matched_title: str | None = None
    bench: str | None = None
    judge: str | None = None
    decision_date: str | None = None
    cnr: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _result(c: Citation, verdict: str, row: dict | None = None, note: str | None = None) -> Result:
    parties = f"{c.petitioner} v. {c.respondent}" if c.petitioner else None
    r = Result(c.text, c.start, c.end, verdict, note or MESSAGES[verdict],
               "/".join(c.ctypes) or None, c.number, c.year, parties)
    if row:
        r.case_type, r.matched_title, r.bench = row["ctype"], row["title"], row["bench"]
        r.judge, r.decision_date, r.cnr = row["judge"], row["decision_date"], row["cnr"]
    return r


def _check_number(c: Citation, index: Index) -> Result:
    if index.min_year and c.year and c.year > index.max_year:
        return _result(c, NOT_CHECKABLE, note=f"Filed in {c.year}, after the records end ({index.max_year}).")
    rows = index.find_case(c.ctypes, c.number, c.year)
    if not rows:
        if index.min_year and c.year < index.min_year - 10:
            return _result(c, NOT_CHECKABLE, note=(
                f"Filed in {c.year}; the records only cover decisions from {index.min_year} to "
                f"{index.max_year}. Check it by hand."))
        return _result(c, NOT_FOUND, note=(
            f"No order in this case was found in {index.court_name()} decisions from "
            f"{index.min_year} to {index.max_year}. Possibly invented. If the case is older or "
            "pending, check it by hand."))
    if not (tokens(c.petitioner) or tokens(c.respondent)):
        return _result(c, FOUND, rows[0])
    for row in rows:
        if parties_match(c.petitioner, c.respondent, row["petitioner"], row["respondent"]):
            return _result(c, VERIFIED, row)
    titles = list(dict.fromkeys(r["title"] for r in rows))
    if len(titles) == 1:
        note = f"{titles[0]} exists, but the cited party names do not match it."
    else:
        note = (f"{len(titles)} cases have this number (in different benches), but none is between "
                f"the cited parties. One of them: {titles[0]}.")
    return _result(c, PARTY_MISMATCH, rows[0], note=note)


def _check_parties(c: Citation, index: Index) -> Result:
    words = sorted(tokens(c.petitioner) | tokens(c.respondent), key=len, reverse=True)[:4]
    if len(words) < 2:
        return _result(c, NOT_CHECKABLE, note="Too few distinctive names to search for.")
    for row in index.search_parties(words):
        if parties_match(c.petitioner, c.respondent, row["petitioner"], row["respondent"]):
            if c.year is None or abs(row["cyear"] - c.year) <= 3 or str(c.year) in (row["decision_date"] or ""):
                return _result(c, VERIFIED, row, note="A case between these parties was found.")
    return _result(c, NOT_CHECKABLE, note=(
        "No case between these parties was found in the records. Names are often spelled "
        "differently, so check it by hand."))


def check_text(text: str, index: Index, mode: str | None = None) -> list[Result]:
    """Find and check every citation in text. Mode: off, lite (case numbers) or full (also names)."""
    mode = mode or default_mode()
    if mode == "off":
        return []
    results = []
    for c in find_citations(text):
        if c.kind == "case_number":
            results.append(_check_number(c, index))
        elif mode == "full":
            results.append(_check_parties(c, index))
    return results


def summary(results: list[Result]) -> dict:
    counts = {}
    for r in results:
        counts[r.verdict] = counts.get(r.verdict, 0) + 1
    flagged = counts.get(NOT_FOUND, 0) + counts.get(PARTY_MISMATCH, 0)
    return {"citations": len(results), "flagged": flagged, "by_verdict": counts}
