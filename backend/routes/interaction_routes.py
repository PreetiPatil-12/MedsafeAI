from flask import Blueprint, jsonify, request

from services.fuzzy_match import match_name
from services.rxnorm_service import lookup_term
from services.interaction_service import check_interactions, overall_status
from utils.jwt_helper import login_required

interaction_bp = Blueprint("interactions", __name__)
MAX_DRUGS = 15


@interaction_bp.post("/check")
@login_required
def check():
    """Manual checker. Body: {"drugs": ["aspirin", "Dolo 650", ...]}"""
    data = request.get_json(silent=True) or {}
    raw = data.get("drugs")
    if not isinstance(raw, list) or not raw:
        return jsonify({"error": "Provide a non-empty 'drugs' list"}), 400
    if len(raw) > MAX_DRUGS:
        return jsonify({"error": f"At most {MAX_DRUGS} medicines at a time"}), 400

    resolved, unrecognized, seen = [], [], set()
    for entry in raw:
        entry = str(entry).strip()
        if not entry:
            continue
        # try the whole entry, then each word ("Dolo 650" -> "dolo")
        result = match_name(entry) or next(
            (m for m in (match_name(w) for w in entry.split()) if m), None
        )
        if not result:
            remote = next((r for r in (lookup_term(w) for w in entry.split()) if r), None)
            if remote:
                result = (remote["names"], remote["confidence"], "rxnorm")
        if not result:
            unrecognized.append(entry)
            continue
        names, confidence, match_type = result
        for name in names:
            if name not in seen:
                seen.add(name)
                resolved.append({"name": name, "confidence": confidence,
                                 "match_type": match_type, "matched_text": entry})

    interactions = check_interactions(resolved)
    return jsonify({
        "drugs": resolved,
        "unrecognized": unrecognized,
        "interactions": interactions,
        "status": overall_status(interactions),
    })
