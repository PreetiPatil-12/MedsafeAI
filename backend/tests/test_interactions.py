import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import Config  # noqa: E402
from services.interaction_service import check_interactions, overall_status  # noqa: E402


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    monkeypatch.setattr(Config, "ENABLE_OPENFDA_OVERLAP", False)


def test_warfarin_nsaid_major():
    res = check_interactions(["warfarin", "ibuprofen"])
    assert res[0]["severity"] == "Major"
    assert overall_status(res) == "danger"


def test_specific_rule_wins_over_class_rule():
    res = check_interactions([{"name": "aspirin"}, {"name": "ibuprofen"}])
    assert len(res) == 1 and "aspirin" in res[0]["message"].lower()


def test_class_rule_applies():
    res = check_interactions(["diclofenac", "naproxen"])
    assert res[0]["severity"] == "Moderate"


def test_topical_skipped_and_safe():
    res = check_interactions(["mupirocin", "warfarin"])
    assert res == [] and overall_status(res) == "safe"


def test_no_interaction():
    assert check_interactions(["paracetamol", "cetirizine"]) == []


def test_sorted_by_severity():
    res = check_interactions(["paracetamol", "warfarin", "ibuprofen"])
    sev = [r["severity"] for r in res]
    assert sev == ["Major", "Minor"]
