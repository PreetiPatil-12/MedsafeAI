"""MongoDB access. A single lazily-created client is shared by the app."""
from pymongo import ASCENDING, DESCENDING, MongoClient

from config import Config

_client = None
_db_override = None  # used by tests


def get_db():
    global _client
    if _db_override is not None:
        return _db_override
    if _client is None:
        _client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
    return _client[Config.MONGO_DB_NAME]


def set_db(database):
    """Inject a database (e.g. mongomock) – for tests only."""
    global _db_override
    _db_override = database


def ensure_indexes():
    db = get_db()
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.prescriptions.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.drug_cache.create_index([("drug", ASCENDING)], unique=True)
    db.rxnorm_cache.create_index([("term", ASCENDING)], unique=True)
    db.profiles.create_index([("user_id", ASCENDING)], unique=True)
