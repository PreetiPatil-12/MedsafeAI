# MedSafe AI

AI-assisted prescription management and medication-safety app. Upload a photo of a
prescription, extract the text with OCR, identify the medicines, and check them for
potential interactions. Every analysed prescription is stored in your personal history.

> **Disclaimer:** MedSafe AI is an educational / academic project. It is **not** a medical
> device and does not give medical advice. Its interaction list is a small curated subset
> and OCR can misread handwriting. Always confirm with a doctor or pharmacist.

## Features

| Area | What it does |
|------|--------------|
| Prescription upload & management | Upload prescription images, keep them, view details, delete them |
| OCR extraction | [OCR.space](https://ocr.space/) API turns the image into text (large photos are auto-shrunk for the free tier) |
| Medicine identification | Two stages: (1) a local list matched with **RapidFuzz** (typos, Indian brands such as *Dolo 650* → paracetamol, strengths like `500 mg`), then (2) **NLM's free RxNorm API** for any medicine not in the local list, so detection is not limited to a fixed list. Lookups are cached in MongoDB |
| Interaction checker | Curated rules (e.g. warfarin + NSAIDs, tramadol + SSRIs) plus an optional, clearly labelled openFDA adverse-effect overlap hint. New medicines are also checked against your earlier prescriptions |
| Manual checker | Type medicine names and check them without a prescription |
| Profile & history | JWT-secured accounts, profile (age, allergies, conditions), full prescription history |

## Tech stack

| Component | Technology |
|-----------|-----------|
| Frontend | React 18 (JSX), React Router, Tailwind CSS |
| Backend | Python, Flask |
| Database | MongoDB |
| Auth | JWT (PyJWT) |
| OCR | OCR.space API |
| Text matching | RapidFuzz + NLM RxNorm API (no key needed) |
| Communication | REST APIs |

## Project structure

```
MedSafe-AI/
├── backend/
│   ├── app.py                 # Flask app factory / entry point
│   ├── config.py, db.py       # configuration (env vars) and MongoDB access
│   ├── routes/                # auth, user, prescription, interactions endpoints
│   ├── services/              # OCR, drug extraction, fuzzy matching, interaction logic
│   ├── utils/jwt_helper.py    # token creation + @login_required
│   ├── tests/                 # pytest suite (no network / MongoDB needed)
│   └── .env.example
└── frontend/
    └── src/                   # pages, components, API client
```

## Getting started

Prerequisites: Python 3.10+, Node.js 18+, MongoDB running locally
(or a MongoDB Atlas URI), and a free [OCR.space API key](https://ocr.space/ocrapi/freekey).

### 1. Backend

Windows (PowerShell):

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then edit .env (OCR key + JWT secret)
python app.py
```

macOS / Linux:

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env
python app.py
```

Generate a JWT secret with `python -c "import secrets; print(secrets.token_hex(32))"`.
The API runs on <http://127.0.0.1:5000>.

### 2. Frontend

```bash
cd frontend
npm install
npm start
```

Opens on <http://localhost:3000>. To point at a different API, copy
`frontend/.env.example` to `frontend/.env` and edit `REACT_APP_API_URL`.

### 3. Tests

```bash
cd backend
python -m pytest
```

## API reference

All endpoints except register/login/health need `Authorization: Bearer <token>`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | `{name, email, password}` (password ≥ 8 chars) |
| POST | `/api/auth/login` | `{email, password}` → `{token, name}` |
| GET | `/api/auth/me` | Current user |
| GET / PUT | `/api/user/profile` | Read / update name, age, allergies, conditions |
| POST | `/api/prescription/upload` | Multipart field `file` → OCR, medicines, interactions; saved to history |
| GET | `/api/prescription/history` | All saved prescriptions (newest first) |
| GET | `/api/prescription/stats` | Counts for the dashboard |
| GET | `/api/prescription/<id>` | One prescription |
| GET | `/api/prescription/<id>/image` | The uploaded image |
| DELETE | `/api/prescription/<id>` | Delete a prescription and its image |
| POST | `/api/interactions/check` | `{drugs: ["aspirin", "warfarin"]}` → resolved names + interactions |
| GET | `/api/health` | Health check |

Interaction status: `safe` (nothing found), `warning` (Minor/Moderate), `danger` (Major).

## How medicine detection works

1. OCR text is split into words. Each word is matched against the local list (exact, brand alias, or RapidFuzz fuzzy match >= 85%).
2. Words that are *not* in the local list but look like a medicine in context (after `Tab.`/`Cap.`/`Syp.`, or just before a strength such as `500 mg`) are looked up in RxNorm (`approximateTerm`), at most 12 per prescription. A result is accepted only if its name closely resembles the word, and the active ingredient is returned (e.g. a brand name becomes its generic).
3. Confidence: 100 exact, 95 brand alias, otherwise the similarity score (RxNorm matches are capped at 95). Anything under 90 is shown as "(verify)".

Limits: RxNorm covers US-marketed drugs, so many Indian-only brands still rely on the local alias list. The interaction rules only know the curated drugs/classes, so a newly detected medicine can be *identified* without any interaction rules applying to it. Set `ENABLE_RXNORM_LOOKUP=0` to use the local list only.

## Extending the medicine data

- Add medicines and classes in `backend/services/drug_data.py` (canonical names are single lowercase words).
- Add interaction rules in `backend/services/interaction_rules.py`.

## Security notes

- Never commit `.env`. Rotate any API key or secret that has ever been committed.
- Uploaded prescriptions are personal health data. They are stored on disk under
  `backend/uploads/` with random file names and are only served to their owner.
- For production, run behind HTTPS with a production WSGI server (e.g. gunicorn/waitress) and `FLASK_DEBUG=0`.

## License

MIT – see [LICENSE](LICENSE).
