import os
import sys

import mongomock
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import db  # noqa: E402
from app import create_app  # noqa: E402
from config import Config  # noqa: E402


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Tests never touch the network; RxNorm tests opt back in with mocks."""
    monkeypatch.setattr(Config, "ENABLE_RXNORM_LOOKUP", False)
    monkeypatch.setattr(Config, "ENABLE_OPENFDA_OVERLAP", False)


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "ENABLE_OPENFDA_OVERLAP", False)
    db.set_db(mongomock.MongoClient()["medsafe_test"])
    db.ensure_indexes()
    yield create_app({"UPLOAD_FOLDER": str(tmp_path), "TESTING": True})
    db.set_db(None)


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth(client):
    client.post("/api/auth/register",
                json={"name": "Test", "email": "t@example.com", "password": "password123"})
    token = client.post("/api/auth/login",
                        json={"email": "t@example.com", "password": "password123"}).json["token"]
    return {"Authorization": f"Bearer {token}"}
