from bson import ObjectId
from flask import Blueprint, g, jsonify, request

import db
from utils.jwt_helper import login_required

user_bp = Blueprint("user", __name__)

PROFILE_FIELDS = ("age", "allergies", "conditions")


def _profile_response(user_id):
    users, profiles = db.get_db().users, db.get_db().profiles
    user = users.find_one({"_id": ObjectId(user_id)}, {"password": 0}) or {}
    profile = profiles.find_one({"user_id": user_id}) or {}
    return {
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "age": profile.get("age"),
        "allergies": profile.get("allergies", ""),
        "conditions": profile.get("conditions", ""),
    }


@user_bp.get("/profile")
@login_required
def get_profile():
    return jsonify(_profile_response(g.user_id))


@user_bp.route("/profile", methods=["PUT", "POST"])
@login_required
def save_profile():
    data = request.get_json(silent=True) or {}

    update = {}
    if "age" in data:
        age = data["age"]
        if age in ("", None):
            update["age"] = None
        else:
            try:
                age = int(age)
            except (TypeError, ValueError):
                return jsonify({"error": "Age must be a number"}), 400
            if not 0 < age < 130:
                return jsonify({"error": "Age is out of range"}), 400
            update["age"] = age
    for field in ("allergies", "conditions"):
        if field in data:
            update[field] = str(data[field] or "").strip()[:500]

    if update:
        db.get_db().profiles.update_one({"user_id": g.user_id}, {"$set": update}, upsert=True)

    name = (data.get("name") or "").strip()
    if name:
        db.get_db().users.update_one({"_id": ObjectId(g.user_id)}, {"$set": {"name": name}})

    return jsonify(_profile_response(g.user_id))
