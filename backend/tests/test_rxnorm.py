import os
import sys

import mongomock
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import db  # noqa: E402
from config import Config  # noqa: E402
from services import rxnorm_service as rx  # noqa: E402
from services.drug_extractor import extract_drugs  # noqa: E402

# Fake RxNorm: maps a term to (rxcui, name, tty) and rxcui to ingredients
CONCEPTS = {
    "glucobay": ("11", "Glucobay", "BN"),
    "acarbose": ("12", "acarbose", "IN"),
    "tylenol": ("13", "Tylenol", "BN"),
}
INGREDIENTS = {"11": ["acarbose"], "13": ["acetaminophen"]}
calls = []


def fake_get(path, params):
    calls.append(path)
    if path == "/approximateTerm":
        c = CONCEPTS.get(params["term"])
        return {"approximateGroup": {"candidate": [{"rxcui": c[0]}] if c else [{"rxcui": "99"}]}}
    rxcui = path.split("/")[2]
    if path.endswith("/properties"):
        for _, (rid, name, tty) in CONCEPTS.items():
            if rid == rxcui:
                return {"properties": {"name": name, "tty": tty}}
        return {"properties": {"name": "completely different thing", "tty": "IN"}}
    return {"relatedGroup": {"conceptGroup": [
        {"tty": "IN", "conceptProperties": [{"name": n} for n in INGREDIENTS.get(rxcui, [])]}]}}


@pytest.fixture(autouse=True)
def rx_on(monkeypatch):
    calls.clear()
    monkeypatch.setattr(Config, "ENABLE_RXNORM_LOOKUP", True)
    monkeypatch.setattr(rx, "_get", fake_get)
    db.set_db(mongomock.MongoClient()["rx_test"])
    yield
    db.set_db(None)


def test_unknown_drug_resolved_via_rxnorm():
    out = extract_drugs("Tab. Glucobay 50mg twice daily")
    assert out[0]["name"] == "acarbose"
    assert out[0]["match_type"] == "rxnorm"
    assert out[0]["dose"] == "50 mg"
    assert out[0]["confidence"] <= 95


def test_us_names_normalised_to_our_rule_names():
    assert rx.lookup_term("tylenol")["names"] == ["paracetamol"]


def test_words_without_medicine_context_are_not_looked_up():
    assert extract_drugs("Glucobay is mentioned here with no form or strength") == []
    assert calls == []


def test_dissimilar_candidate_rejected():
    assert extract_drugs("Tab Zzqwerty 10mg") == []


def test_results_are_cached_including_negatives():
    rx.lookup_term("glucobay"); n = len(calls)
    rx.lookup_term("glucobay")
    assert len(calls) == n
    rx.lookup_term("zzqwerty"); n = len(calls)
    assert rx.lookup_term("zzqwerty") is None and len(calls) == n


def test_service_failure_is_not_cached_and_does_not_crash(monkeypatch):
    def down(path, params):
        raise rx.RxNormError("offline")
    monkeypatch.setattr(rx, "_get", down)
    assert rx.lookup_term("glucobay") is None
    assert db.get_db().rxnorm_cache.count_documents({}) == 0
    assert extract_drugs("Tab. Glucobay 50mg") == []


def test_lookup_cap_per_prescription(monkeypatch):
    monkeypatch.setattr(Config, "RXNORM_MAX_LOOKUPS", 2)
    text = "\n".join(f"Tab Drugname{chr(97+i)}x 10mg" for i in range(6)).replace("Drugname", "Qdrug")
    extract_drugs(text)
    assert calls.count("/approximateTerm") <= 2


def test_local_list_still_wins_without_network():
    out = extract_drugs("Tab Paracetamol 500mg")
    assert out[0]["match_type"] == "exact" and calls == []
