"""Prescription history helpers."""
from bson import ObjectId

import db


def get_previous_drugs(user_id, exclude_id=None):
    """Unique drugs from the user's saved prescriptions (as dicts with `name`)."""
    query = {"user_id": user_id}
    if exclude_id is not None:
        query["_id"] = {"$ne": ObjectId(exclude_id)}

    seen, drugs = set(), []
    for doc in db.get_db().prescriptions.find(query, {"drugs": 1}):
        for drug in doc.get("drugs", []):
            if isinstance(drug, dict) and drug.get("name") and drug["name"] not in seen:
                seen.add(drug["name"])
                drugs.append(drug)
    return drugs
