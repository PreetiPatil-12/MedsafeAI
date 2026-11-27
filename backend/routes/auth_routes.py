import re

from bson import ObjectId
from flask import Blueprint, g, jsonify, request
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

import db
from utils.jwt_helper import generate_token, login_required

auth_bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name:
        return jsonify({"error": "Name is required"}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "A valid email is required"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    try:
        db.get_db().users.insert_one({
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
        })
    except DuplicateKeyError:
        return jsonify({"error": "An account with this email already exists"}), 409

    return jsonify({"message": "User registered"}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = db.get_db().users.find_one({"email": email})
    if user and check_password_hash(user["password"], password):
        return jsonify({"token": generate_token(user["_id"]), "name": user.get("name", "")})

    return jsonify({"error": "Invalid email or password"}), 401


@auth_bp.get("/me")
@login_required
def me():
    if not ObjectId.is_valid(g.user_id):
        return jsonify({"error": "Invalid user"}), 400
    user = db.get_db().users.find_one({"_id": ObjectId(g.user_id)}, {"_id": 0, "password": 0})
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)
