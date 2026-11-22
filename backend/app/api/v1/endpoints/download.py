import os
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models

router = APIRouter()


@router.get("/download/{job_id}")
def download_pdf(
    job_id: str,
    mode: str = Query(None, description="Optional compression mode: high_quality, balanced, small"),
    db: Session = Depends(get_db),
):
    """
    Download the generated handwritten notebook PDF.
    Supports selecting original or compressed mode.
    """
    job = db.query(models.ConversionJob).filter(models.ConversionJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Document conversion has not completed yet.")

    target_file = None
    if mode:
        for gf in job.generated_files:
            if gf.compression_mode == mode:
                target_file = gf
                break

    if not target_file and job.generated_files:
        target_file = job.generated_files[0]

    if not target_file or not os.path.exists(target_file.output_path):
        raise HTTPException(status_code=404, detail="Requested PDF file not found on server.")

    clean_filename = f"qalivo-notes-{job.id[:8]}.pdf"
    return FileResponse(
        path=target_file.output_path,
        media_type="application/pdf",
        filename=clean_filename,
        headers={"Content-Disposition": f'attachment; filename="{clean_filename}"'},
    )
