"""
Storage service — local filesystem implementation.
Can be extended to support S3/R2 by swapping the backend.
"""
import os
import shutil
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from ..core.config import settings


def _ensure_dir(path: str):
    Path(path).mkdir(parents=True, exist_ok=True)


def get_upload_path(filename: str) -> str:
    """Return absolute path for uploaded source PDFs."""
    base = Path(settings.LOCAL_STORAGE_PATH) / "uploads"
    _ensure_dir(str(base))
    clean_name = Path(filename).name.replace(" ", "_")
    unique = f"{uuid.uuid4().hex}_{clean_name}"
    return str((base / unique).resolve())


def get_output_path(job_id: str, suffix: str = ".pdf") -> str:
    """Return absolute path for generated output files."""
    base = Path(settings.LOCAL_STORAGE_PATH) / "outputs"
    _ensure_dir(str(base))
    return str((base / f"{job_id}{suffix}").resolve())


def save_upload(file_bytes: bytes, filename: str) -> str:
    """Save uploaded file and return its storage path."""
    path = get_upload_path(filename)
    with open(path, "wb") as f:
        f.write(file_bytes)
    return path


def get_download_url(job_id: str) -> str:
    """Generate a download URL."""
    return f"/api/v1/download/{job_id}"


def delete_file(path: str):
    """Delete a file if it exists."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def cleanup_expired(hours: int = 24):
    """Remove files older than the specified retention period."""
    base = Path(settings.LOCAL_STORAGE_PATH) / "uploads"
    if not base.exists():
        return
    cutoff = datetime.now() - timedelta(hours=hours)
    for f in base.iterdir():
        if f.is_file() and datetime.fromtimestamp(f.stat().st_mtime) < cutoff:
            try:
                f.unlink()
            except Exception:
                pass
