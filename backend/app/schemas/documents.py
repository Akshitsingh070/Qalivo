from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    file_size: int
    page_count: int
    has_text: bool
    has_scanned: bool
    uploaded_at: datetime


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    fileSize: int
    pageCount: int
    uploadedAt: str
    storageUrl: str
    hasText: bool
    hasScanned: bool
