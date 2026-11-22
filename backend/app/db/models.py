from sqlalchemy import Column, String, Integer, BigInteger, DateTime, ForeignKey, Text, JSON, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from .base import Base


def gen_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    plan = Column(String, default="free")  # free | pro | team
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    filename = Column(String, nullable=False)
    storage_path = Column(String, nullable=False)
    file_size = Column(BigInteger, nullable=False)
    page_count = Column(Integer, default=0)
    has_text = Column(Boolean, default=True)
    has_scanned = Column(Boolean, default=False)
    upload_ip = Column(String)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    user = relationship("User", back_populates="documents")
    jobs = relationship("ConversionJob", back_populates="document", cascade="all, delete-orphan")


class HandwritingStyle(Base):
    __tablename__ = "handwriting_styles"
    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    type = Column(String, default="font")  # font | ai
    model_version = Column(String)
    font_name = Column(String)
    preview_path = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ConversionJob(Base):
    __tablename__ = "conversion_jobs"
    id = Column(String, primary_key=True, default=gen_uuid)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    status = Column(String, default="pending")  # pending | processing | completed | failed
    progress = Column(Integer, default=0)
    message = Column(String, default="Queued")
    generation_engine = Column(String, default="font")
    style_id = Column(String, ForeignKey("handwriting_styles.id"), nullable=True)
    settings = Column(JSON, default={})
    error_detail = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    document = relationship("Document", back_populates="jobs")
    generated_files = relationship("GeneratedFile", back_populates="job", cascade="all, delete-orphan")


class GeneratedFile(Base):
    __tablename__ = "generated_files"
    id = Column(String, primary_key=True, default=gen_uuid)
    job_id = Column(String, ForeignKey("conversion_jobs.id"), nullable=False)
    output_path = Column(String, nullable=False)
    file_size = Column(BigInteger, default=0)
    compression_mode = Column(String)  # high_quality | balanced | small
    page_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    job = relationship("ConversionJob", back_populates="generated_files")
