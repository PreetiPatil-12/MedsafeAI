"""openFDA adverse-event lookups (with MongoDB caching).

Used only for an *informational, heuristic* overlap check – shared reported
adverse events do not prove that two drugs interact.
"""
import datetime

import requests

import db
from config import Config

def _utcnow():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


EVENT_URL = "https://api.fda.gov/drug/event.json"
TOP_N = 60


def _get_cached(drug):
    doc = db.get_db().drug_cache.find_one({"drug": drug})
    if not doc:
        return None
    updated = doc.get("updated_at")
    if updated and (_utcnow() - updated).days > Config.OPENFDA_CACHE_DAYS:
        return None
    return doc.get("effects")


def _save_cached(drug, effects):
    db.get_db().drug_cache.update_one(
        {"drug": drug},
        {"$set": {"drug": drug, "effects": effects, "updated_at": _utcnow()}},
        upsert=True,
    )


def get_adverse_effects(drug_name):
    """Return the most frequently reported reaction terms (lowercase) for a drug."""
    drug = drug_name.strip().lower()
    try:
        cached = _get_cached(drug)
        if cached is not None:
            return cached
    except Exception:
        pass  # cache is best-effort

    params = {
        "search": f'patient.drug.openfda.generic_name:"{drug}"',
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": TOP_N,
    }
    try:
        resp = requests.get(EVENT_URL, params=params, timeout=8)
        if resp.status_code != 200:
            return []
        effects = [r["term"].lower() for r in resp.json().get("results", []) if r.get("term")]
    except (requests.RequestException, ValueError):
        return []

    if effects:
        try:
            _save_cached(drug, effects)
        except Exception:
            pass
    return effects
