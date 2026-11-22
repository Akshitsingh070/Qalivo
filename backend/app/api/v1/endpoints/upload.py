import os
import logging
from pathlib import Path
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, UploadFile, File, HTTPException, Request, Depends
from sqlalchemy.orm import Session

from ....core.config import settings
from ....db.session import get_db
from ....db import models
from ....services.pdf_processor import pdf_processor
from ....services.storage import save_upload

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_SIZE_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


@router.post("/upload")
async def upload_pdf(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Validates and stores an uploaded PDF file.
    Inspects page count and detects text vs scanned pages.
    """
    filename = Path(file.filename or "document.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files (.pdf) are supported.")

    contents = await file.read()
    if len(contents) > MAX_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum size of {settings.MAX_FILE_SIZE_MB} MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF document."
        )

    storage_path = save_upload(contents, filename)

    try:
        meta = pdf_processor.validate(storage_path)
    except ValueError as e:
        if os.path.exists(storage_path):
            os.remove(storage_path)
        raise HTTPException(status_code=400, detail=str(e))

    now = datetime.now(timezone.utc)
    doc = models.Document(
        filename=filename,
        storage_path=storage_path,
        file_size=len(contents),
        page_count=meta.get("page_count", 1),
        has_text=meta.get("has_text", True),
        has_scanned=meta.get("has_scanned", False),
        upload_ip=request.client.host if request.client else None,
        uploaded_at=now,
        expires_at=now + timedelta(hours=24),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "id": doc.id,
        "filename": doc.filename,
        "fileSize": doc.file_size,
        "pageCount": doc.page_count,
        "uploadedAt": doc.uploaded_at.isoformat(),
        "storageUrl": f"/api/v1/preview/{doc.id}",
        "hasText": doc.has_text,
        "hasScanned": doc.has_scanned,
    }
