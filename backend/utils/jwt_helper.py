"""JWT creation/verification and a `login_required` decorator."""
import datetime
from functools import wraps

import jwt
from flask import g, jsonify, request

from config import Config


def generate_token(user_id):
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "user_id": str(user_id),
        "iat": now,
        "exp": now + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm="HS256")


def decode_token(token):
    """Return the payload or raise jwt.PyJWTError."""
    return jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])


def _token_from_request():
    header = request.headers.get("Authorization", "")
    parts = header.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def login_required(view):
    """Protect a route. Sets `g.user_id` (str) on success."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        token = _token_from_request()
        if not token:
            return jsonify({"error": "Authentication required"}), 401
        try:
            g.user_id = decode_token(token)["user_id"]
        except (jwt.PyJWTError, KeyError):
            return jsonify({"error": "Invalid or expired token"}), 401
        return view(*args, **kwargs)

    return wrapper
