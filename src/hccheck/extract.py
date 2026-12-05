"""Find High Court case citations in free text, such as an AI-written legal draft."""
import re
from dataclasses import dataclass, field

# Full names used in drafts -> case-type codes used in the court records.
# Several codes are listed where the court uses more than one for the same kind of case.
LONG_NAMES = {
    "criminal writ petition": ["WP", "WPCR", "CRWP"],
    "writ petition": ["WP", "WPCR", "WPL", "WPST"],
    "public interest litigation": ["PIL", "PILST"],
    "anticipatory bail application": ["ABA"],
    "criminal bail application": ["BA"],
    "bail application": ["BA"],
    "first appeal": ["FA"],
    "second appeal": ["SA"],
    "criminal appeal": ["APEAL", "APL", "CRA"],
    "criminal revision application": ["REVN"],
    "civil revision application": ["CRA"],
    "appeal from order": ["AO"],
    "letters patent appeal": ["LPA"],
    "criminal application": ["APPLN", "APL"],
    "civil application": ["CA", "CAF", "CAW", "CAO", "CAS", "CAA", "CAC"],
    "interim application": ["IA"],
    "contempt petition": ["CP"],
    "commercial arbitration petition": ["CARBP"],
    "arbitration petition": ["ARBP", "CARBP"],
    "arbitration appeal": ["ARBAP", "CARAP"],
    "income tax appeal": ["ITXA"],
    "execution application": ["EXA"],
    "transfer petition": ["TP"],
    "miscellaneous civil application": ["MCA"],
    "review petition": ["RPW", "RP"],
    "family court appeal": ["FCA"],
    "notice of motion": ["NMS"],
}

# Short forms -> codes. Dots and spaces are removed before lookup ("W.P." -> "WP").
SHORT_FORMS = {
    "WP": ["WP", "WPCR", "WPL", "WPST"], "CRIWP": ["WP", "WPCR", "CRWP"], "CRWP": ["WP", "WPCR", "CRWP"],
    "PIL": ["PIL", "PILST"], "BA": ["BA"], "ABA": ["ABA"], "CRIBA": ["BA"], "FA": ["FA"],
    "SA": ["SA"], "AO": ["AO"], "LPA": ["LPA"], "CRA": ["CRA"], "CRIAPPEAL": ["APEAL", "APL"],
    "APEAL": ["APEAL"], "APL": ["APL"], "REVN": ["REVN"], "CA": ["CA", "CAF", "CAW", "CAO"],
    "IA": ["IA"], "CP": ["CP"], "ARBP": ["ARBP", "CARBP"], "CARBP": ["CARBP"], "ITXA": ["ITXA"],
    "EXA": ["EXA"], "TP": ["TP"], "MCA": ["MCA"], "FCA": ["FCA"], "APPLN": ["APPLN"],
    "CRIAPPLN": ["APPLN", "APL"], "SLP": [],
}

_long_alt = "|".join(sorted((re.escape(k) for k in LONG_NAMES), key=len, reverse=True))
LONG_RE = re.compile(
    rf"\b({_long_alt})\s*(?:\((?:st|stamp|l|lodging)\)\s*)?(?:nos?\.?|number|no)?\s*"
    rf"\(?(?:st\.?\s*)?(\d{{1,6}})\)?\s*(?:of|/)\s*(\d{{4}})\b",
    re.IGNORECASE)
SHORT_RE = re.compile(
    r"\b((?:Cri(?:minal)?\.?\s*)?[A-Z](?:\.?\s?[A-Z]){0,4}\.?)\s*(?:\((?:ST|L)\)\s*)?"
    r"(?:Nos?\.?\s*|/)?(\d{1,6})\s*(?:of|/)\s*(\d{4})\b")
_NAME = r"[A-Z][A-Za-z.&'@-]*(?:\s+(?:[A-Z][A-Za-z.&'@-]*|of|and|the|&|@|alias|for|through|thr\.?))*"
PARTY_RE = re.compile(
    rf"({_NAME})\s+(?i:v\.|vs\.?|versus|v/s\.?)\s+({_NAME})"
    r"(?=\s*(?:,|\(|\[|;|\.(?:\s|$)|$|\n|\s(?:in|reported|decided|dated|being)\b))")
LEAD_INS = re.compile(r"^(?:(?:The|In|See|Also|Reliance|Relied|Upon|On|And|Further|Similarly|Per|Cf\.?|"
                      r"However|Moreover|Thus|Hence|Placed|Court|Petitioner|Respondent|Relies|Held)\s+)+")


def _clean_name(name: str) -> str:
    return LEAD_INS.sub("", name.strip(" ,(:")).strip()


@dataclass
class Citation:
    text: str                  # the exact words found in the draft
    start: int
    end: int
    ctypes: list[str]          # possible case-type codes
    number: int | None = None
    year: int | None = None
    petitioner: str | None = None
    respondent: str | None = None
    kind: str = "case_number"  # "case_number" or "party_names"
    notes: list[str] = field(default_factory=list)


def _short_codes(raw: str) -> list[str] | None:
    key = re.sub(r"[\s.]", "", raw).upper().replace("CRIMINAL", "CRI")
    return SHORT_FORMS.get(key)


_ABBREV = {"v", "vs", "no", "nos", "nos", "p", "w", "a", "b", "cri", "crl", "st", "smt", "mr", "dr",
           "ltd", "pvt", "co", "bom", "hc", "j", "jj", "anr", "ors", "s", "o", "m", "civ", "appl"}


def _last_sentence_end(text: str) -> int:
    """Index of the last full stop that ends a sentence (not 'v.' or 'No.'), or a newline."""
    best = text.rfind("\n")
    for m in re.finditer(r"([A-Za-z]+)\.\s", text):
        if m.group(1).lower() not in _ABBREV and len(m.group(1)) > 1 and m.start() > best:
            best = m.end() - 2
    return best


def _nearby_parties(text: str, start: int, end: int):
    """Look for 'A v. B' just before or just after a case number in the same sentence."""
    before = text[max(0, start - 250):start]
    after = text[end:end + 250]
    cut = _last_sentence_end(before)
    candidates = list(PARTY_RE.finditer(before[cut + 1:]))
    if candidates:
        return _clean_name(candidates[-1].group(1)), _clean_name(candidates[-1].group(2))
    m = PARTY_RE.search(after.split("\n")[0][:250])
    if m and re.fullmatch(r"[\s,(:\-]*", after[:m.start()]):
        return _clean_name(m.group(1)), _clean_name(m.group(2))
    return None, None


def find_citations(text: str) -> list[Citation]:
    """Return every case citation found, in the order they appear."""
    found: list[Citation] = []
    taken: list[tuple[int, int]] = []

    def overlaps(a, b):
        return any(a < e and b > s for s, e in taken)

    for m in LONG_RE.finditer(text):
        name, num, year = m.group(1).lower(), int(m.group(2)), int(m.group(3))
        found.append(Citation(m.group(0), m.start(), m.end(), LONG_NAMES[name], num, year))
        taken.append((m.start(), m.end()))
    for m in SHORT_RE.finditer(text):
        if overlaps(m.start(), m.end()):
            continue
        codes = _short_codes(m.group(1))
        if not codes:
            continue
        found.append(Citation(m.group(0), m.start(), m.end(), codes, int(m.group(2)), int(m.group(3))))
        taken.append((m.start(), m.end()))
    for c in found:
        c.petitioner, c.respondent = _nearby_parties(text, c.start, c.end)
    # Party-only citations, e.g. "Shetty Auto v. MMRDA (2024) Bom HC", with no case number.
    for m in PARTY_RE.finditer(text):
        if overlaps(m.start(), m.end()) or any(
                c.petitioner and _clean_name(m.group(1)) == c.petitioner for c in found):
            continue
        tail = text[m.end():m.end() + 60]
        year = re.search(r"\b(19[5-9]\d|20[0-4]\d)\b", tail)
        if not re.search(r"\b(Bom|Bombay|HC|High Court)\b", tail + text[max(0, m.start() - 60):m.start()]):
            continue
        found.append(Citation(m.group(0), m.start(), m.end(), [], None, int(year.group(1)) if year else None,
                              _clean_name(m.group(1)), _clean_name(m.group(2)), kind="party_names"))
    return sorted(found, key=lambda c: c.start)
