import base64
import io
import os
import uuid
from pathlib import Path

from PIL import Image
from fastapi import HTTPException, UploadFile

from config import get_settings

settings = get_settings()

ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MAX_BYTES = settings.max_upload_size_mb * 1024 * 1024
MAX_DIMENSION = 1024  # resize longest side to this


def _get_upload_dir(session_id: int) -> Path:
    path = Path(settings.upload_dir) / str(session_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_upload(file: UploadFile, session_id: int) -> tuple[str, str, str]:
    """
    Validate, resize, save an uploaded image.
    Returns (file_path, base64_data, mime_type)
    """
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}. Use JPEG, PNG, or WEBP.")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(400, f"File too large. Max {settings.max_upload_size_mb} MB.")

    # Open and resize with Pillow
    try:
        img = Image.open(io.BytesIO(data))
    except Exception:
        raise HTTPException(400, "Could not read image file.")

    # Convert to RGB (handles PNG with alpha, etc.)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    # Resize to max dimension while keeping aspect ratio
    w, h = img.size
    if max(w, h) > MAX_DIMENSION:
        scale = MAX_DIMENSION / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    # Save as JPEG
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    buf.seek(0)
    jpeg_bytes = buf.read()

    # Save to disk
    filename = f"{uuid.uuid4().hex}.jpg"
    upload_dir = _get_upload_dir(session_id)
    file_path = upload_dir / filename
    file_path.write_bytes(jpeg_bytes)

    # Return base64 for AI provider
    b64 = base64.b64encode(jpeg_bytes).decode("utf-8")
    return str(file_path), b64, "image/jpeg"


def load_image_as_b64(file_path: str) -> tuple[str, str]:
    """Load a previously saved image as base64. Returns (b64, mime_type)."""
    data = Path(file_path).read_bytes()
    return base64.b64encode(data).decode("utf-8"), "image/jpeg"
