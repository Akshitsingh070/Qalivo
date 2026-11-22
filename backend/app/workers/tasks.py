"""
Background Workers and Conversion Pipeline
Processes PDF text extraction, handwriting generation, notebook page rendering,
and compression jobs.
Can run as Celery async tasks or synchronously in dev mode.
"""
import os
import logging
from datetime import datetime, timezone
from typing import Dict, Any

from .celery_app import celery_app
from ..db.session import SessionLocal
from ..db import models
from ..services.pdf_processor import pdf_processor
from ..services.font_engine import font_engine
from ..services.compression_engine import compression_engine
from ..services.storage import get_output_path

logger = logging.getLogger(__name__)


def update_job_status(db, job_id: str, **kwargs):
    """Helper to update a conversion job in the database."""
    job = db.query(models.ConversionJob).filter(models.ConversionJob.id == job_id).first()
    if job:
        for k, v in kwargs.items():
            setattr(job, k, v)
        db.commit()
        db.refresh(job)
    return job


def run_conversion_pipeline(job_id: str, document_path: str, settings: Dict[str, Any]) -> Dict[str, Any]:
    """
    Core conversion pipeline:
    1. Parse and extract text from uploaded PDF (with OCR detection)
    2. Segment content into structured notebook elements
    3. Render realistic handwritten notebook pages (font-based or AI model fallback)
    4. Compile rendered pages into final notebook PDF
    5. Save output file records and update job status
    """
    db = SessionLocal()
    try:
        update_job_status(
            db, job_id,
            status="processing",
            progress=15,
            message="Extracting document text and layout..."
        )

        pages = pdf_processor.extract_pages(document_path)
        page_count = len(pages)

        update_job_status(
            db, job_id,
            progress=35,
            message=f"Extracted {page_count} page(s). Rendering handwriting..."
        )

        engine_type = settings.get("engine", "font")
        output_pdf_path = get_output_path(job_id, suffix=".pdf")

        if engine_type == "ai":
            logger.info(f"AI engine requested for job {job_id}; utilizing font engine fallback.")
            update_job_status(
                db, job_id,
                message="AI model in development; using high-fidelity font engine..."
            )

        pages_elements = [p.elements for p in pages]
        update_job_status(
            db, job_id,
            progress=60,
            message="Composing notebook margins, ruled lines, and ink textures..."
        )

        success = font_engine.render_document_to_pdf(pages_elements, settings, output_pdf_path)

        if not success or not os.path.exists(output_pdf_path):
            raise RuntimeError("Failed to compose handwritten PDF pages.")

        output_file_size = os.path.getsize(output_pdf_path)

        gen_file = models.GeneratedFile(
            job_id=job_id,
            output_path=output_pdf_path,
            file_size=output_file_size,
            compression_mode="original",
            page_count=page_count,
        )
        db.add(gen_file)

        update_job_status(
            db, job_id,
            status="completed",
            progress=100,
            message="Handwriting generation complete!",
            completed_at=datetime.now(timezone.utc),
        )
        db.commit()

        return {
            "status": "completed",
            "output_path": output_pdf_path,
            "page_count": page_count,
            "file_size": output_file_size,
        }

    except Exception as e:
        logger.error(f"Conversion failed for job {job_id}: {e}", exc_info=True)
        update_job_status(
            db, job_id,
            status="failed",
            progress=0,
            message=f"Conversion error: {str(e)}",
            error_detail=str(e),
        )
        raise
    finally:
        db.close()


@celery_app.task(bind=True, name="tasks.convert_document")
def convert_document(self, job_id: str, document_path: str, settings: Dict[str, Any]):
    """Celery task entry point for document conversion."""
    return run_conversion_pipeline(job_id, document_path, settings)


@celery_app.task(bind=True, name="tasks.compress_document")
def compress_document_task(self, job_id: str, mode: str = "balanced"):
    """Celery task entry point for PDF compression."""
    db = SessionLocal()
    try:
        job = db.query(models.ConversionJob).filter(models.ConversionJob.id == job_id).first()
        if not job or not job.generated_files:
            return {"error": "Job or generated file not found"}

        source_file = job.generated_files[0]
        input_path = source_file.output_path
        output_path = input_path.replace(".pdf", f"_{mode}.pdf")

        stats = compression_engine.compress(input_path, output_path, mode)

        compressed_record = models.GeneratedFile(
            job_id=job_id,
            output_path=output_path,
            file_size=stats["compressed_size"],
            compression_mode=mode,
            page_count=source_file.page_count,
        )
        db.add(compressed_record)
        db.commit()

        return stats
    finally:
        db.close()
