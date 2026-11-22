from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any


class ConversionSettings(BaseModel):
    engine: str = Field(default="font", description="font or ai")
    style: str = Field(default="neat", description="neat, casual, cursive, rounded, slanted")
    inkColor: str = Field(default="blue", description="blue, black, red")
    paper: str = Field(default="ruled", description="ruled, plain, grid")
    fontSize: int = Field(default=18, ge=10, le=40)
    lineSpacing: float = Field(default=1.8, ge=1.0, le=3.0)
    letterSpacing: float = Field(default=0.5, ge=-2.0, le=5.0)
    marginTop: int = Field(default=60, ge=20, le=200)
    marginLeft: int = Field(default=80, ge=20, le=200)
    writingSlant: float = Field(default=-5.0, ge=-20.0, le=20.0)
    writingDensity: float = Field(default=0.85, ge=0.5, le=1.0)


class ConversionRequest(BaseModel):
    document_id: str
    settings: ConversionSettings = Field(default_factory=ConversionSettings)


class ConversionJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    documentId: str
    status: str
    progress: int
    message: str
    engine: str
    settings: Dict[str, Any]
    createdAt: str
    completedAt: Optional[str] = None
    outputUrl: Optional[str] = None


class CompressRequest(BaseModel):
    job_id: str
    mode: str = "balanced"  # high_quality | balanced | small


class CompressResponse(BaseModel):
    job_id: str
    mode: str
    original_size: int
    compressed_size: int
    compression_percent: float
