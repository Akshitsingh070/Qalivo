import os
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models

router = APIRouter()


@router.get("/preview/{id}")
def preview_document_or_job(id: str, page: int = 1, db: Session = Depends(get_db)):
    """
    Returns preview information or rendered page for a document or conversion job.
    """
    # Check if id is a conversion job
    job = db.query(models.ConversionJob).filter(models.ConversionJob.id == id).first()
    if job and job.generated_files:
        gen_file = job.generated_files[0]
        if os.path.exists(gen_file.output_path):
            return FileResponse(
                path=gen_file.output_path,
                media_type="application/pdf",
                filename=f"preview-{job.id[:8]}.pdf",
            )

    # Check if id is a document
    doc = db.query(models.Document).filter(models.Document.id == id).first()
    if doc and os.path.exists(doc.storage_path):
        return FileResponse(
            path=doc.storage_path,
            media_type="application/pdf",
            filename=doc.filename,
        )

    raise HTTPException(status_code=404, detail="Preview resource not found.")
