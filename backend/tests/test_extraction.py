import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.drug_extractor import extract_drugs  # noqa: E402
from services.fuzzy_match import correct_drug_name, match_name  # noqa: E402


def names(text):
    return {d["name"] for d in extract_drugs(text)}


def test_exact_and_dose():
    out = extract_drugs("Rx\nTab. Azithromycin 500mg 1-0-0 x 3 days")
    assert out[0]["name"] == "azithromycin"
    assert out[0]["dose"] == "500 mg"
    assert out[0]["confidence"] == 100


def test_ocr_typo_is_fuzzy_matched():
    out = extract_drugs("Tab Paracetamo1 500 mg")
    assert out[0]["name"] == "paracetamol"
    assert out[0]["match_type"] == "fuzzy"


def test_brand_alias_expands_to_generics():
    assert names("Combiflam 1 tab SOS") == {"ibuprofen", "paracetamol"}
    assert "paracetamol" in names("Dolo650 twice daily")


def test_non_drug_words_ignored():
    assert names("Patient name: Ramesh Kumar. Chief complaint: fever for 3 days. Follow up") == set()


def test_similar_names_not_confused():
    assert names("Cetirizine 10mg") == {"cetirizine"}
    assert names("Levocetirizine 5mg") == {"levocetirizine"}


def test_dedupe_and_empty():
    assert len(extract_drugs("Aspirin 75mg. aspirin 75 mg")) == 1
    assert extract_drugs("") == []


def test_correct_drug_name():
    assert correct_drug_name("Ibuprofin")[0] == "ibuprofen"
    assert match_name("zzzzzzzz") is None
