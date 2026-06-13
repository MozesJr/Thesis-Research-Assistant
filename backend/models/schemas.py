"""Pydantic schemas for API I/O."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator
import json

from models.paper import PaperStatus


class PaperImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    page: int
    image_index: int
    file_path: str
    width: Optional[int] = None
    height: Optional[int] = None
    caption: Optional[str] = None


class PaperListItem(BaseModel):
    """Summary card representation for the paper library list view."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    upload_date: datetime
    status: PaperStatus

    title: Optional[str] = None
    authors: list[str] = []
    year: Optional[int] = None
    summary: Optional[str] = None

    num_pages: Optional[int] = None
    num_chunks: Optional[int] = None
    num_images: Optional[int] = None

    @field_validator("authors", mode="before")
    @classmethod
    def parse_authors(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                return parsed if isinstance(parsed, list) else []
            except (json.JSONDecodeError, ValueError):
                return []
        return v


class PaperDetailOut(PaperListItem):
    """Full detail representation for a single paper."""

    abstract: Optional[str] = None
    methods: Optional[str] = None
    dataset: Optional[str] = None
    key_findings: Optional[str] = None
    error_message: Optional[str] = None

    images: list[PaperImageOut] = []


class PaperOut(PaperListItem):
    """Kept for backward-compat with Step 2 (alias of PaperListItem)."""
    pass


class UploadResponse(BaseModel):
    paper_id: str
    filename: str
    status: PaperStatus
    num_pages: Optional[int] = None
    num_chunks: Optional[int] = None
    num_images: Optional[int] = None

    class ChatRequest(BaseModel):
    question: str
    top_k: int = 6
    paper_id: Optional[str] = None  # restrict to a single paper, if provided


class ChatCitation(BaseModel):
    marker: int
    paper_id: Optional[str] = None
    title: str
    page: Optional[int] = None
    section: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    citations: list[ChatCitation]
    has_context: bool

class LiteratureReviewRequest(BaseModel):
    paper_ids: list[str] = Field(..., min_length=1)


class LiteratureReviewPaperRef(BaseModel):
    id: str
    title: str
    citation_key: str
    year: Optional[int] = None
    authors: list[str] = []


class LiteratureReviewResponse(BaseModel):
    draft: str
    papers: list[LiteratureReviewPaperRef]
    missing_paper_ids: list[str]
    has_content: bool