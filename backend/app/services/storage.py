"""Private local file storage with magic-byte validation, SHA-256 hashing, and safe deletion."""

from __future__ import annotations

import hashlib
import uuid
from pathlib import Path

from fastapi import HTTPException, status

from app.core.config import get_settings


ALLOWED_MIME_BY_EXT: dict[str, str] = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_magic_bytes(data: bytes, extension: str) -> str:
    """Validate file signature matches an allowed medical document format (PDF, JPG, PNG)."""
    ext = extension.lower()
    if ext not in ALLOWED_MIME_BY_EXT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Allowed formats: PDF, JPG, PNG.",
        )

    if ext == ".pdf" and data.startswith(b"%PDF-"):
        return "application/pdf"
    if ext in (".jpg", ".jpeg") and data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if ext == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="File content does not match the declared file extension.",
    )


class PrivateLocalStorage:
    """Stores medical reports in a private non-public directory scoped per user_id."""

    def __init__(self, base_dir: str | None = None) -> None:
        settings = get_settings()
        self.base_dir = Path(base_dir or settings.LOCAL_STORAGE_PATH).resolve()
        self.uploads_dir = (self.base_dir / "uploads").resolve()
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    def _safe_user_dir(self, user_id: str) -> Path:
        user_dir = (self.uploads_dir / str(user_id)).resolve()
        if not str(user_dir).startswith(str(self.uploads_dir)):
            raise HTTPException(status_code=400, detail="Invalid storage path.")
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    def save_upload(self, user_id: str, original_filename: str, data: bytes) -> tuple[str, str]:
        """Validate, save file privately, and return (relative_stored_path, mime_type)."""
        settings = get_settings()
        if len(data) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
        if len(data) > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
            )

        ext = Path(original_filename).suffix.lower()
        mime_type = validate_magic_bytes(data, ext)

        user_dir = self._safe_user_dir(user_id)
        safe_name = f"{uuid.uuid4().hex}{ext}"
        dest = (user_dir / safe_name).resolve()
        if not str(dest).startswith(str(user_dir)):
            raise HTTPException(status_code=400, detail="Invalid storage destination.")

        dest.write_bytes(data)
        rel_path = dest.relative_to(self.base_dir).as_posix()
        return rel_path, mime_type

    def resolve_path(self, relative_path: str) -> Path:
        full_path = (self.base_dir / relative_path).resolve()
        if not str(full_path).startswith(str(self.uploads_dir)):
            raise HTTPException(status_code=403, detail="Access outside private storage is forbidden.")
        return full_path

    def delete_file(self, relative_path: str) -> None:
        try:
            full_path = self.resolve_path(relative_path)
            if full_path.exists() and full_path.is_file():
                full_path.unlink()
        except Exception:
            # Do not crash DB deletion if file is already absent on disk.
            pass
