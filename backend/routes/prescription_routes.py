import datetime
import os
import uuid

from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

import db
from services.drug_extractor import extract_drugs
from services.history_service import get_previous_drugs
from services.interaction_service import check_interactions, overall_status
from services.ocr_service import OCRError, extract_text
from utils.jwt_helper import login_required

prescription_bp = Blueprint("prescription", __name__)


def _serialize(doc, include_text=True):
    out = {
        "id": str(doc["_id"]),
        "filename": doc.get("original_filename", ""),
        "drugs": doc.get("drugs", []),
        "interactions": doc.get("interactions", []),
        "status": doc.get("status", "safe"),
        "created_at": doc["created_at"].isoformat() + "Z" if doc.get("created_at") else None,
    }
    if include_text:
        out["text"] = doc.get("text", "")
    return out


def _find_owned(prescription_id):
    if not ObjectId.is_valid(prescription_id):
        return None
    return db.get_db().prescriptions.find_one(
        {"_id": ObjectId(prescription_id), "user_id": g.user_id}
    )


def _allowed(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_EXTENSIONS"], ext


@prescription_bp.post("/upload")
@login_required
def upload():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400

    ok, ext = _allowed(file.filename)
    if not ok:
        allowed = ", ".join(sorted(current_app.config["ALLOWED_EXTENSIONS"]))
        return jsonify({"error": f"Unsupported file type. Allowed: {allowed}"}), 400

    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(folder, stored_name)
    file.save(filepath)

    try:
        text = extract_text(filepath)
    except OCRError as exc:
        os.remove(filepath)
        return jsonify({"error": str(exc)}), 422

    drugs = extract_drugs(text)

    # Check the new medicines against each other AND against earlier prescriptions
    previous = get_previous_drugs(g.user_id)
    combined, seen = [], set()
    for drug in drugs + previous:
        if drug["name"] not in seen:
            seen.add(drug["name"])
            combined.append(drug)
    interactions = check_interactions(combined)

    doc = {
        "user_id": g.user_id,
        "original_filename": secure_filename(file.filename),
        "stored_filename": stored_name,
        "text": text,
        "drugs": drugs,
        "interactions": interactions,
        "status": overall_status(interactions),
        "created_at": datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
    }
    doc["_id"] = db.get_db().prescriptions.insert_one(doc).inserted_id
    return jsonify(_serialize(doc)), 201


@prescription_bp.get("/history")
@login_required
def history():
    docs = db.get_db().prescriptions.find({"user_id": g.user_id}).sort("created_at", -1)
    return jsonify([_serialize(d) for d in docs])


@prescription_bp.get("/stats")
@login_required
def stats():
    docs = list(db.get_db().prescriptions.find({"user_id": g.user_id}))
    medicines = {d["name"] for doc in docs for d in doc.get("drugs", []) if d.get("name")}
    return jsonify({
        "prescriptions": len(docs),
        "medicines": len(medicines),
        "warnings": sum(1 for d in docs if d.get("status") in ("warning", "danger")),
    })


@prescription_bp.get("/<prescription_id>")
@login_required
def detail(prescription_id):
    doc = _find_owned(prescription_id)
    if not doc:
        return jsonify({"error": "Prescription not found"}), 404
    return jsonify(_serialize(doc))


@prescription_bp.get("/<prescription_id>/image")
@login_required
def image(prescription_id):
    doc = _find_owned(prescription_id)
    if not doc:
        return jsonify({"error": "Prescription not found"}), 404
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], doc["stored_filename"])


@prescription_bp.delete("/<prescription_id>")
@login_required
def delete(prescription_id):
    doc = _find_owned(prescription_id)
    if not doc:
        return jsonify({"error": "Prescription not found"}), 404

    db.get_db().prescriptions.delete_one({"_id": doc["_id"]})
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], doc.get("stored_filename", ""))
    if doc.get("stored_filename") and os.path.isfile(path):
        os.remove(path)
    return jsonify({"message": "Deleted"})
