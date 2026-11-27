"""Turn raw OCR text into a list of recognised medicines.

Two stages:
  1. Local list + RapidFuzz (fast, offline, handles OCR typos and Indian brands).
  2. RxNorm lookup for words the local list does not know, but only for words that
     *look* like a medicine in context (after "Tab."/"Cap."/"Syp." or before "500 mg").
"""
import re
from concurrent.futures import ThreadPoolExecutor

from config import Config
from services.drug_data import FORM_WORDS, STOPWORDS
from services.fuzzy_match import match_name
from services.rxnorm_service import lookup_term

TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9]{2,}")
DOSE_RE = re.compile(r"(\d+(?:\.\d+)?)\s?(mg|mcg|g|ml|iu)\b", re.IGNORECASE)
FORM_BEFORE_RE = re.compile(
    r"\b(tab|tabs|tablet|cap|caps|capsule|syp|syrup|inj|injection|oint|ointment|cream|gel|drops?)\.?\s*$",
    re.IGNORECASE,
)
DOSE_WINDOW = 30  # characters after the drug name to look for a strength


def _strip_trailing_digits(token):
    # OCR often glues strength to the name: "Dolo650" -> "Dolo"
    return re.sub(r"\d+$", "", token)


def _dose_after(text, end):
    m = DOSE_RE.search(text[end: end + DOSE_WINDOW])
    return f"{m.group(1)} {m.group(2).lower()}" if m else None


def _looks_like_medicine(text, m):
    """Context check used before spending a network lookup on a word."""
    if FORM_BEFORE_RE.search(text[max(0, m.start() - 12): m.start()]):
        return True
    return bool(DOSE_RE.search(text[m.end(): m.end() + DOSE_WINDOW]))


def _add(found, name, confidence, match_type, raw, dose):
    existing = found.get(name)
    if existing is None or confidence > existing["confidence"]:
        found[name] = {
            "name": name,
            "confidence": confidence,
            "match_type": match_type,
            "matched_text": raw,
            "dose": dose or (existing or {}).get("dose"),
        }


def extract_drugs(text):
    """Return a list of dicts: name, confidence, match_type, matched_text, dose.

    De-duplicated by canonical name, ordered by first appearance (local matches first).
    """
    if not text:
        return []

    found = {}
    unknown = {}  # raw word -> dose, candidates for the RxNorm lookup
    for m in TOKEN_RE.finditer(text):
        raw = _strip_trailing_digits(m.group())
        low = raw.lower()
        if low in STOPWORDS or low in FORM_WORDS:
            continue

        dose = _dose_after(text, m.end())
        result = match_name(raw)
        if result:
            names, confidence, match_type = result
            for name in names:
                _add(found, name, confidence, match_type, raw, dose)
        elif raw.isalpha() and len(raw) >= 4 and _looks_like_medicine(text, m):
            unknown.setdefault(low, (raw, dose))

    if Config.ENABLE_RXNORM_LOOKUP and unknown:
        items = list(unknown.items())[: Config.RXNORM_MAX_LOOKUPS]
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(lambda kv: lookup_term(kv[0]), items))
        for (_, (raw, dose)), res in zip(items, results):
            if res:
                for name in res["names"]:
                    _add(found, name, res["confidence"], "rxnorm", raw, dose)

    return list(found.values())
