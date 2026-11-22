from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models

router = APIRouter()


@router.get("/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    """Retrieve conversion job status and progress."""
    job = db.query(models.ConversionJob).filter(models.ConversionJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    output_url = f"/api/v1/download/{job.id}" if job.status == "completed" else None

    return {
        "id": job.id,
        "documentId": job.document_id,
        "status": job.status,
        "progress": job.progress,
        "message": job.message,
        "engine": job.generation_engine,
        "settings": job.settings or {},
        "createdAt": job.created_at.isoformat(),
        "completedAt": job.completed_at.isoformat() if job.completed_at else None,
        "outputUrl": output_url,
    }
