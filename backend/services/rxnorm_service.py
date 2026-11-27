"""Look up medicine names in NLM's RxNorm API (free, no API key).

Used as a second stage when a word is not in the local drug list, so detection is
not limited to a hand-maintained list. Docs: https://lhncbc.nlm.nih.gov/RxNav/APIs/

Flow for one term:
  /approximateTerm      -> candidate concepts for a (possibly misspelled) name
  /rxcui/{id}/properties -> the concept's name and term type
  /rxcui/{id}/related?tty=IN -> the active ingredient(s) behind a brand / product

We accept a candidate only if its name really looks like the typed word (RapidFuzz),
because RxNorm's own approximate-match scores have no absolute meaning.
"""
import datetime
import re

import requests
from rapidfuzz import fuzz

import db
from config import Config
from services.drug_data import BRAND_ALIASES, DRUGS, FORM_WORDS

BASE_URL = "https://rxnav.nlm.nih.gov/REST"
TIMEOUT = 6
MIN_SIMILARITY = 80   # candidate name must resemble the typed word at least this much
MAX_CONFIDENCE = 95   # remote matches never claim to be as certain as a local exact match
CANDIDATES = 4


class RxNormError(Exception):
    """Network / service problem (results are NOT cached when this happens)."""


def _utcnow():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def _get(path, params):
    try:
        resp = requests.get(f"{BASE_URL}{path}.json", params=params, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except (requests.RequestException, ValueError) as exc:
        raise RxNormError(str(exc)) from exc


def normalize_ingredient(name):
    """Map an RxNorm ingredient name onto the names used by our interaction rules."""
    name = name.lower().strip()
    if name in BRAND_ALIASES:
        return BRAND_ALIASES[name][0]
    if name in DRUGS:
        return name
    first = name.split()[0] if name.split() else name
    if first in DRUGS:          # e.g. "isosorbide mononitrate" -> "isosorbide"
        return first
    return name


def _similarity(term, name):
    words = [w for w in re.findall(r"[a-z]+", name.lower()) if w not in FORM_WORDS]
    return max((fuzz.ratio(term, w) for w in words), default=0)


def _ingredients(rxcui, tty, name):
    if tty == "IN":
        return [name]
    data = _get(f"/rxcui/{rxcui}/related", {"tty": "IN"})
    out = []
    for group in (data.get("relatedGroup") or {}).get("conceptGroup") or []:
        for prop in group.get("conceptProperties") or []:
            if prop.get("name"):
                out.append(prop["name"])
    return out


def _lookup_remote(term):
    data = _get("/approximateTerm", {"term": term, "maxEntries": CANDIDATES, "option": 1})
    seen = set()
    for cand in (data.get("approximateGroup") or {}).get("candidate") or []:
        rxcui = cand.get("rxcui")
        if not rxcui or rxcui in seen:
            continue
        seen.add(rxcui)

        props = (_get(f"/rxcui/{rxcui}/properties", {}).get("properties")) or {}
        name = props.get("name") or ""
        similarity = _similarity(term, name)
        if similarity < MIN_SIMILARITY:
            continue

        ingredients = _ingredients(rxcui, props.get("tty"), name)
        names = []
        for ing in ingredients:
            norm = normalize_ingredient(ing)
            if norm not in names:
                names.append(norm)
        if names:
            return {"names": names, "confidence": min(int(similarity), MAX_CONFIDENCE)}
    return None


def _cache_get(term):
    """Return (hit, value). value may be None for a cached 'not a drug'."""
    doc = db.get_db().rxnorm_cache.find_one({"term": term})
    if not doc:
        return False, None
    age = (_utcnow() - doc["updated_at"]).days if doc.get("updated_at") else 10**6
    if age > Config.RXNORM_CACHE_DAYS:
        return False, None
    return True, doc.get("result")


def _cache_set(term, result):
    db.get_db().rxnorm_cache.update_one(
        {"term": term},
        {"$set": {"term": term, "result": result, "updated_at": _utcnow()}},
        upsert=True,
    )


def lookup_term(term):
    """Return {"names": [...], "confidence": int} or None if it is not a known drug.

    Service failures also return None but are not cached, so they are retried later.
    """
    if not Config.ENABLE_RXNORM_LOOKUP:
        return None
    term = (term or "").strip().lower()
    if len(term) < 4 or not term.isalpha():
        return None

    try:
        hit, value = _cache_get(term)
        if hit:
            return value
    except Exception:
        pass  # cache is best-effort

    try:
        result = _lookup_remote(term)
    except RxNormError:
        return None

    try:
        _cache_set(term, result)
    except Exception:
        pass
    return result
