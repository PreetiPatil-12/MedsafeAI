import io

from PIL import Image

import routes.prescription_routes as pr


def fake_image(name="rx.png"):
    buf = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buf, format="PNG")
    buf.seek(0)
    return (buf, name)


def test_register_validation_and_duplicate(client):
    assert client.post("/api/auth/register", json={"email": "bad"}).status_code == 400
    ok = {"name": "A", "email": "a@x.com", "password": "password123"}
    assert client.post("/api/auth/register", json=ok).status_code == 201
    assert client.post("/api/auth/register", json=ok).status_code == 409


def test_login_and_me(client, auth):
    me = client.get("/api/auth/me", headers=auth)
    assert me.status_code == 200 and me.json["email"] == "t@example.com"
    assert "password" not in me.json
    bad = client.post("/api/auth/login", json={"email": "t@example.com", "password": "nope"})
    assert bad.status_code == 401


def test_protected_routes_need_token(client):
    for path in ("/api/prescription/history", "/api/user/profile", "/api/auth/me"):
        assert client.get(path).status_code == 401
    assert client.post("/api/interactions/check", json={"drugs": ["a"]}).status_code == 401


def test_profile_roundtrip(client, auth):
    r = client.put("/api/user/profile", headers=auth,
                   json={"age": 30, "allergies": "penicillin", "conditions": ""})
    assert r.status_code == 200 and r.json["age"] == 30
    assert client.get("/api/user/profile", headers=auth).json["allergies"] == "penicillin"
    assert client.put("/api/user/profile", headers=auth, json={"age": "abc"}).status_code == 400


def test_upload_history_delete_flow(client, auth, monkeypatch):
    monkeypatch.setattr(pr, "extract_text", lambda p: "Tab Warfarin 5mg\nTab Ibuprofen 400mg")

    r = client.post("/api/prescription/upload", headers=auth,
                    data={"file": fake_image()}, content_type="multipart/form-data")
    assert r.status_code == 201
    body = r.json
    assert body["status"] == "danger"
    assert {d["name"] for d in body["drugs"]} == {"warfarin", "ibuprofen"}

    hist = client.get("/api/prescription/history", headers=auth).json
    assert len(hist) == 1
    pid = hist[0]["id"]
    assert client.get(f"/api/prescription/{pid}/image", headers=auth).status_code == 200
    assert client.get("/api/prescription/stats", headers=auth).json["warnings"] == 1

    assert client.delete(f"/api/prescription/{pid}", headers=auth).status_code == 200
    assert client.get("/api/prescription/history", headers=auth).json == []


def test_previous_prescriptions_are_cross_checked(client, auth, monkeypatch):
    texts = iter(["Tab Warfarin 5mg", "Tab Ibuprofen 400mg"])
    monkeypatch.setattr(pr, "extract_text", lambda p: next(texts))
    for _ in range(2):
        r = client.post("/api/prescription/upload", headers=auth,
                        data={"file": fake_image()}, content_type="multipart/form-data")
    assert r.json["status"] == "danger"


def test_users_cannot_see_each_others_prescriptions(client, auth, monkeypatch):
    monkeypatch.setattr(pr, "extract_text", lambda p: "Tab Aspirin 75mg")
    pid = client.post("/api/prescription/upload", headers=auth,
                      data={"file": fake_image()}, content_type="multipart/form-data").json["id"]
    client.post("/api/auth/register",
                json={"name": "B", "email": "b@x.com", "password": "password123"})
    tok = client.post("/api/auth/login", json={"email": "b@x.com", "password": "password123"}).json["token"]
    other = {"Authorization": f"Bearer {tok}"}
    assert client.get(f"/api/prescription/{pid}", headers=other).status_code == 404
    assert client.delete(f"/api/prescription/{pid}", headers=other).status_code == 404


def test_upload_rejects_bad_type_and_ocr_failure(client, auth, monkeypatch):
    bad = client.post("/api/prescription/upload", headers=auth,
                      data={"file": (io.BytesIO(b"x"), "evil.exe")},
                      content_type="multipart/form-data")
    assert bad.status_code == 400

    def boom(path):
        raise pr.OCRError("No text could be detected in the image.")
    monkeypatch.setattr(pr, "extract_text", boom)
    r = client.post("/api/prescription/upload", headers=auth,
                    data={"file": fake_image()}, content_type="multipart/form-data")
    assert r.status_code == 422


def test_manual_checker(client, auth):
    r = client.post("/api/interactions/check", headers=auth,
                    json={"drugs": ["Ecosprin", "warfrin", "xyzabc"]})
    assert r.status_code == 200
    assert r.json["unrecognized"] == ["xyzabc"]
    assert r.json["status"] == "danger"
    assert client.post("/api/interactions/check", headers=auth, json={"drugs": []}).status_code == 400
