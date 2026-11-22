import logging
import socket
from urllib.parse import urlparse
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from ....core.config import settings
from ....db.session import get_db
from ....db import models
from ....schemas.jobs import ConversionRequest
from ....workers.tasks import run_conversion_pipeline

logger = logging.getLogger(__name__)
router = APIRouter()


def _is_redis_available() -> bool:
    """Quick 0.1s socket probe to check if Redis broker is reachable."""
    try:
        parsed = urlparse(settings.REDIS_URL)
        host = parsed.hostname or "localhost"
        port = parsed.port or 6379
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.1)
        res = sock.connect_ex((host, port))
        sock.close()
        return res == 0
    except Exception:
        return False


@router.post("/convert")
def start_conversion(req: ConversionRequest, db: Session = Depends(get_db)):
    """
    Initiates handwriting conversion for an uploaded PDF.
    Dispatches task via Celery worker if available; falls back to immediate synchronous execution.
    """
    doc = db.query(models.Document).filter(models.Document.id == req.document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    settings_dict = req.settings.model_dump()

    job = models.ConversionJob(
        document_id=doc.id,
        status="pending",
        progress=0,
        message="Queued for processing",
        generation_engine=req.settings.engine,
        settings=settings_dict,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    dispatched_async = False
    if _is_redis_available():
        try:
            from ....workers.tasks import convert_document
            convert_document.delay(job.id, doc.storage_path, settings_dict)
            dispatched_async = True
            logger.info(f"Dispatched job {job.id} to Celery worker.")
        except Exception as e:
            logger.warning(f"Celery dispatch failed ({e}); falling back to synchronous execution.")

    if not dispatched_async:
        try:
            run_conversion_pipeline(job.id, doc.storage_path, settings_dict)
            db.refresh(job)
        except Exception as ex:
            logger.error(f"Synchronous execution failed: {ex}")
            db.refresh(job)

    return {
        "id": job.id,
        "documentId": job.document_id,
        "status": job.status,
        "progress": job.progress,
        "message": job.message,
        "engine": job.generation_engine,
        "settings": job.settings,
        "createdAt": job.created_at.isoformat(),
    }
