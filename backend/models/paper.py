"""SQLAlchemy ORM models for papers and extracted images."""
import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Integer, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class PaperStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXED = "indexed"
    METADATA_EXTRACTED = "metadata_extracted"
    FAILED = "failed"


def generate_id() -> str:
    return uuid.uuid4().hex


class Paper(Base):
    __tablename__ = "papers"

    id = Column(String(32), primary_key=True, default=generate_id)
    filename = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(Enum(PaperStatus), default=PaperStatus.UPLOADED, nullable=False)

    # Filled in later by metadata extraction (Step 3)
    title = Column(String(1024), nullable=True)
    authors = Column(Text, nullable=True)  # JSON-encoded list
    year = Column(Integer, nullable=True)
    abstract = Column(Text, nullable=True)
    methods = Column(Text, nullable=True)
    dataset = Column(Text, nullable=True)
    key_findings = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)

    # Ingestion stats
    num_pages = Column(Integer, nullable=True)
    num_chunks = Column(Integer, nullable=True)
    num_images = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)

    images = relationship(
        "PaperImage", back_populates="paper", cascade="all, delete-orphan"
    )


class PaperImage(Base):
    __tablename__ = "paper_images"

    id = Column(String(32), primary_key=True, default=generate_id)
    paper_id = Column(String(32), ForeignKey("papers.id"), nullable=False)
    page = Column(Integer, nullable=False)
    image_index = Column(Integer, nullable=False)  # index within the page
    file_path = Column(String(1024), nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    caption = Column(Text, nullable=True)  # filled later (CLIP/vision LLM)

    paper = relationship("Paper", back_populates="images")