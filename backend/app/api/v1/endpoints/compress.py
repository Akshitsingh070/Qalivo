from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models
from ....schemas.jobs import CompressRequest
from ....services.compression_engine import compression_engine

router = APIRouter()


@router.post("/compress")
def compress_pdf(req: CompressRequest, db: Session = Depends(get_db)):
    """
    Compresses an existing converted handwriting PDF.
    Modes supported: 'high_quality', 'balanced', 'small'.
    """
    job = db.query(models.ConversionJob).filter(models.ConversionJob.id == req.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Conversion job not found.")

    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Cannot compress an incomplete job.")

    if not job.generated_files:
        raise HTTPException(status_code=400, detail="No generated PDF output exists for this job.")

    # Find the original or primary generated file
    primary_file = job.generated_files[0]
    input_path = primary_file.output_path
    output_path = input_path.replace(".pdf", f"_{req.mode}.pdf")

    stats = compression_engine.compress(input_path, output_path, req.mode)

    # Save record for the compressed file
    compressed_file_record = models.GeneratedFile(
        job_id=job.id,
        output_path=output_path,
        file_size=stats["compressed_size"],
        compression_mode=req.mode,
        page_count=primary_file.page_count,
    )
    db.add(compressed_file_record)
    db.commit()

    return {
        "job_id": req.job_id,
        "mode": req.mode,
        **stats,
    }
