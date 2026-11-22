from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models

router = APIRouter()


@router.get("/history")
def get_conversion_history(db: Session = Depends(get_db)):
    """Retrieve history of recent conversions."""
    jobs = db.query(models.ConversionJob).order_by(models.ConversionJob.created_at.desc()).limit(30).all()
    results = []
    for j in jobs:
        doc = db.query(models.Document).filter(models.Document.id == j.document_id).first()
        results.append({
            "id": j.id,
            "documentId": j.document_id,
            "filename": doc.filename if doc else "Document",
            "fileSize": doc.file_size if doc else 0,
            "pageCount": doc.page_count if doc else 1,
            "status": j.status,
            "engine": j.generation_engine,
            "createdAt": j.created_at.isoformat() if j.created_at else "",
            "downloadUrl": f"/api/v1/download/{j.id}" if j.status == "completed" else None,
        })
    return results
