"""Interaction checking: curated rules first, optional openFDA overlap second."""
from itertools import combinations

from config import Config
from services.drug_data import DRUGS
from services.interaction_rules import MAJOR, MINOR, MODERATE, RULES, SEVERITY_ORDER

# Reaction terms that are too generic / reporting noise to indicate an interaction
NOISE_EFFECTS = {
    "headache", "nausea", "vomiting", "dizziness", "fatigue", "malaise", "pruritus",
    "pain", "diarrhoea", "diarrhea", "depression", "rash", "fever", "pyrexia",
    "drug ineffective", "off label use", "death", "product use issue", "asthenia",
    "drug interaction", "condition aggravated", "therapeutic response unexpected",
    "product quality issue", "intentional product misuse", "overdose",
    "no adverse event", "hypersensitivity", "dyspnoea", "cough", "anxiety",
    "abdominal pain", "decreased appetite", "weight decreased", "insomnia",
}
OVERLAP_MIN_SHARED = 5


def _name(drug):
    return (drug["name"] if isinstance(drug, dict) else str(drug)).strip().lower()


def _tags(name):
    return {name} | DRUGS.get(name, set())


def _curated_match(d1, d2):
    t1, t2 = _tags(d1), _tags(d2)
    best = None
    for a, b, severity, effect, advice in RULES:
        if (a in t1 and b in t2) or (a in t2 and b in t1):
            if best is None or SEVERITY_ORDER[severity] > SEVERITY_ORDER[best[0]]:
                best = (severity, effect, advice)
    return best


def _overlap(d1, d2):
    from services.openfda_service import get_adverse_effects  # lazy: avoids DB at import

    e1 = {e for e in get_adverse_effects(d1) if e not in NOISE_EFFECTS}
    e2 = {e for e in get_adverse_effects(d2) if e not in NOISE_EFFECTS}
    return sorted(e1 & e2)


def check_interactions(drugs):
    """Return a list of interaction findings (empty list = nothing found).

    `drugs` may be a list of dicts with a `name` key or a list of strings.
    """
    names = []
    for d in drugs:
        n = _name(d)
        if n and n not in names:
            names.append(n)

    findings = []
    for d1, d2 in combinations(names, 2):
        # Topical products have minimal systemic exposure
        if "TOPICAL" in DRUGS.get(d1, set()) or "TOPICAL" in DRUGS.get(d2, set()):
            continue

        match = _curated_match(d1, d2)
        if match:
            severity, effect, advice = match
            findings.append({
                "drug1": d1, "drug2": d2, "severity": severity,
                "message": effect, "suggestion": advice,
                "source": "curated", "confidence": 90, "common_effects": [],
            })
            continue

        if Config.ENABLE_OPENFDA_OVERLAP:
            shared = _overlap(d1, d2)
            if len(shared) >= OVERLAP_MIN_SHARED:
                findings.append({
                    "drug1": d1, "drug2": d2, "severity": MINOR,
                    "message": "These medicines share several reported adverse effects "
                               "(informational only – this is not a confirmed interaction).",
                    "suggestion": "Ask your pharmacist if you are unsure about taking them together.",
                    "source": "openfda", "confidence": 50,
                    "common_effects": shared[:5],
                })

    findings.sort(key=lambda f: -SEVERITY_ORDER[f["severity"]])
    return findings


def overall_status(interactions):
    """'danger' (any Major), 'warning' (Moderate/Minor) or 'safe'."""
    severities = {i["severity"] for i in interactions}
    if MAJOR in severities:
        return "danger"
    if MODERATE in severities or MINOR in severities:
        return "warning"
    return "safe"
