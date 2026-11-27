"""Central configuration. All secrets come from environment variables / .env."""
import os
import secrets

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _bool(name, default="1"):
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "medsafe")

    JWT_SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
    JWT_SECRET_IS_EPHEMERAL = not os.getenv("JWT_SECRET")
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", "24"))

    OCR_SPACE_API_KEY = os.getenv("OCR_SPACE_API_KEY", "")
    OCR_SPACE_URL = "https://api.ocr.space/parse/image"

    UPLOAD_FOLDER = os.path.join(BASE_DIR, os.getenv("UPLOAD_FOLDER", "uploads"))
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "gif"}
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

    CORS_ORIGINS = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if o.strip()
    ]

    ENABLE_OPENFDA_OVERLAP = _bool("ENABLE_OPENFDA_OVERLAP", "1")

    # Look up medicines that are not in the local list using NLM's free RxNorm API
    ENABLE_RXNORM_LOOKUP = _bool("ENABLE_RXNORM_LOOKUP", "1")
    RXNORM_CACHE_DAYS = 90
    RXNORM_MAX_LOOKUPS = 12  # per prescription
    OPENFDA_CACHE_DAYS = 30
