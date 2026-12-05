"""Compare party names that may be spelled or shortened differently."""
import re

# Words that appear in many party names and say little about who the party is.
GENERIC = {
    "THE", "OF", "AND", "ORS", "OTHERS", "OTHER", "ANR", "ANOTHER", "MR", "MRS", "MS", "SMT",
    "SHRI", "SHREE", "SAU", "KUM", "DR", "M/S", "MS.", "S/O", "W/O", "D/O", "THR", "THROUGH",
    "ITS", "LTD", "LIMITED", "PVT", "PRIVATE", "CO", "COMPANY", "STATE", "MAHARASHTRA",
    "UNION", "INDIA", "GOVERNMENT", "GOVT", "SECRETARY", "DEPARTMENT", "DEPT", "AT", "IN", "BY",
    "ALIAS", "@", "DECEASED", "DEAD", "LRS", "LR", "LEGAL", "HEIRS", "HEIR", "REP", "REPRESENTED",
    "PROP", "PROPRIETOR", "AGED", "ADULT", "OCC", "R/O", "RESIDING", "VS", "V", "VERSUS",
}


def tokens(name: str | None) -> set[str]:
    """Upper-case words of a name, without punctuation and generic words."""
    if not name:
        return set()
    words = re.findall(r"[A-Z0-9]+", name.upper().replace("S/O", " ").replace("W/O", " ")
                       .replace("D/O", " "))
    return {w for w in words if w not in GENERIC and len(w) > 1}


def all_tokens(name: str | None) -> set[str]:
    """Like tokens(), but keeps generic words such as STATE or MAHARASHTRA."""
    if not name:
        return set()
    return {w for w in re.findall(r"[A-Z0-9]+", name.upper()) if len(w) > 1}


def containment(cited: str | None, recorded: str | None) -> float | None:
    """Share of the cited name's distinctive words found in the recorded name.

    Returns None when the cited name has no distinctive words (e.g. "State of Maharashtra"),
    because then it cannot confirm or deny a match on its own.
    """
    cited_words = tokens(cited)
    if not cited_words:
        return None
    recorded_words = tokens(recorded) | all_tokens(recorded)
    return len(cited_words & recorded_words) / len(cited_words)


def parties_match(cited_pet: str | None, cited_res: str | None,
                  rec_pet: str | None, rec_res: str | None, threshold: float = 0.6) -> bool | None:
    """True if the cited parties match the recorded ones, False if they clearly differ,
    None if the citation gives no distinctive names to compare."""
    scores = []
    for cited, rec, other in ((cited_pet, rec_pet, rec_res), (cited_res, rec_res, rec_pet)):
        score = containment(cited, rec)
        if score is None:
            continue
        # Drafts sometimes swap the sides, so also accept a match with the other party.
        swapped = containment(cited, other) or 0.0
        scores.append(max(score, swapped))
    if not scores:
        return None
    return max(scores) >= threshold
