"""OCR via the OCR.space API."""
import io
import os

import requests
from PIL import Image

from config import Config

FREE_TIER_LIMIT = 1_000_000  # OCR.space free plan: 1 MB per file


class OCRError(Exception):
    """Raised when text extraction fails."""


def _prepare_image(path):
    """Return (filename, bytes). Shrinks large images to fit the free-tier limit."""
    filename = os.path.basename(path)
    if os.path.getsize(path) <= FREE_TIER_LIMIT:
        with open(path, "rb") as f:
            return filename, f.read()

    try:
        img = Image.open(path).convert("RGB")
        for max_side, quality in ((2400, 85), (2000, 80), (1600, 75), (1200, 70)):
            copy = img.copy()
            copy.thumbnail((max_side, max_side))
            buf = io.BytesIO()
            copy.save(buf, format="JPEG", quality=quality)
            if buf.tell() <= FREE_TIER_LIMIT:
                return os.path.splitext(filename)[0] + ".jpg", buf.getvalue()
    except Exception as exc:  # pragma: no cover
        raise OCRError(f"Could not process image: {exc}") from exc
    raise OCRError("Image is too large to process. Please upload a smaller photo.")


def extract_text(image_path):
    if not Config.OCR_SPACE_API_KEY:
        raise OCRError("OCR_SPACE_API_KEY is not configured on the server.")

    filename, data = _prepare_image(image_path)
    payload = {
        "apikey": Config.OCR_SPACE_API_KEY,
        "language": "eng",
        "isOverlayRequired": False,
        "OCREngine": 2,
        "scale": True,
        "detectOrientation": True,
    }
    try:
        resp = requests.post(
            Config.OCR_SPACE_URL, data=payload, files={"file": (filename, data)}, timeout=60
        )
        result = resp.json()
    except (requests.RequestException, ValueError) as exc:
        raise OCRError(f"OCR service unavailable: {exc}") from exc

    if result.get("IsErroredOnProcessing"):
        msg = result.get("ErrorMessage") or "OCR processing failed"
        if isinstance(msg, list):
            msg = "; ".join(msg)
        raise OCRError(msg)

    text = "\n".join(p.get("ParsedText", "") for p in result.get("ParsedResults") or []).strip()
    if not text:
        raise OCRError("No text could be detected in the image.")
    return text
