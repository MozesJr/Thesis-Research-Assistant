"""Orchestrates the full PDF ingestion pipeline: extract -> chunk -> embed -> metadata -> persist."""
import json
import logging
import os
import shutil

from fastapi import UploadFile
from sqlalchemy.orm import Session

from config import settings
from models.paper import Paper, PaperImage, PaperStatus
from services.chunking import chunk_extracted_pdf
from services.metadata_extractor import extract_metadata
from services.pdf_extractor import extract_pdf
from services.vector_store import get_vector_store

logger = logging.getLogger(__name__)


def save_uploaded_pdf(upload: UploadFile, paper_id: str) -> str:
    """Persist the uploaded file to disk and return its path."""
    os.makedirs(settings.pdf_storage_dir, exist_ok=True)

    safe_name = upload.filename or f"{paper_id}.pdf"
    dest_path = os.path.join(settings.pdf_storage_dir, f"{paper_id}_{safe_name}")

    with open(dest_path, "wb") as out_file:
        shutil.copyfileobj(upload.file, out_file)

    return dest_path


def ingest_paper(db: Session, paper: Paper) -> Paper:
    """
    Run the ingestion pipeline for a Paper record that has already been
    created (status=UPLOADED) and whose file is already saved to disk:

      1. Extract text per page + images via PyMuPDF
      2. Chunk text per page/section
      3. Embed chunks and upsert into ChromaDB (metadata: paper_id, page, section)
      4. Persist image records + ingestion stats to SQLite
      5. Extract structured metadata (title/authors/year/abstract/...) via LLM
      6. Update paper status -> METADATA_EXTRACTED (or FAILED on error)
    """
    paper.status = PaperStatus.PROCESSING
    db.commit()

    try:
        extracted = extract_pdf(
            pdf_path=paper.file_path,
            paper_id=paper.id,
            image_output_dir=settings.image_storage_dir,
        )

        chunks = chunk_extracted_pdf(extracted, paper_id=paper.id)

        vector_store = get_vector_store()
        num_added = vector_store.add_chunks(paper_id=paper.id, chunks=chunks)

        # Persist extracted image records
        for img in extracted.all_images:
            db.add(
                PaperImage(
                    paper_id=paper.id,
                    page=img.page,
                    image_index=img.image_index,
                    file_path=img.file_path,
                    width=img.width,
                    height=img.height,
                )
            )

        paper.num_pages = extracted.num_pages
        paper.num_chunks = num_added
        paper.num_images = len(extracted.all_images)
        paper.status = PaperStatus.INDEXED
        paper.error_message = None
        db.commit()

        # --- Metadata extraction (best-effort; does not fail ingestion) ---
        metadata = extract_metadata(extracted)
        paper.title = metadata.title or paper.filename
        paper.authors = json.dumps(metadata.authors)
        paper.year = metadata.year
        paper.abstract = metadata.abstract
        paper.methods = metadata.methods
        paper.dataset = metadata.dataset
        paper.key_findings = metadata.key_findings
        paper.summary = metadata.summary

        if any([metadata.title, metadata.authors, metadata.abstract]):
            paper.status = PaperStatus.METADATA_EXTRACTED

        db.commit()
        db.refresh(paper)

        logger.info(
            "Ingested paper %s: %d pages, %d chunks, %d images, status=%s",
            paper.id, paper.num_pages, paper.num_chunks, paper.num_images, paper.status,
        )
        return paper

    except Exception as exc:
        logger.exception("Ingestion failed for paper %s", paper.id)
        paper.status = PaperStatus.FAILED
        paper.error_message = str(exc)
        db.commit()
        db.refresh(paper)
        raise