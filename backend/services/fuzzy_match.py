"""Fuzzy medicine-name matching with RapidFuzz (handles OCR typos)."""
from rapidfuzz import fuzz, process

from services.drug_data import BRAND_ALIASES, DRUGS

# every name we can recognise -> list of canonical generics
LOOKUP = {name: [name] for name in DRUGS}
LOOKUP.update(BRAND_ALIASES)
VOCAB = list(LOOKUP.keys())

EXACT_MIN_LEN = 3   # exact matches allowed for short brand names ("mox")
FUZZY_MIN_LEN = 5   # short words are too ambiguous for fuzzy matching
FUZZY_CUTOFF = 85   # 0-100 similarity score


def match_name(word):
    """Match one token against the vocabulary.

    Returns (canonical_names, confidence, match_type) or None.
    match_type is one of 'exact', 'brand', 'fuzzy'.
    """
    w = word.lower().strip()
    if len(w) < EXACT_MIN_LEN:
        return None

    if w in DRUGS:
        return [w], 100, "exact"
    if w in BRAND_ALIASES:
        return list(BRAND_ALIASES[w]), 95, "brand"

    if len(w) >= FUZZY_MIN_LEN:
        hit = process.extractOne(w, VOCAB, scorer=fuzz.ratio, score_cutoff=FUZZY_CUTOFF)
        if hit:
            matched, score, _ = hit
            return list(LOOKUP[matched]), int(round(score)), "fuzzy"
    return None


def correct_drug_name(name):
    """Return (canonical_or_original, confidence). Used by the manual checker."""
    result = match_name(name)
    if result:
        canon, conf, _ = result
        return canon[0], conf
    return name.strip().lower(), 0
