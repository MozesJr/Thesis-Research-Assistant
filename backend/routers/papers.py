"""Paper upload/ingestion, library (list), and detail endpoints."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from database import get_db
from models.paper import Paper, PaperStatus
from models.schemas import PaperDetailOut, PaperListItem, UploadResponse
from services.ingestion_service import ingest_paper, save_uploaded_pdf

router = APIRouter(prefix="/papers", tags=["papers"])


@router.post("/upload", response_model=UploadResponse)
def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    paper = Paper(filename=file.filename, file_path="", status=PaperStatus.UPLOADED)
    db.add(paper)
    db.commit()
    db.refresh(paper)

    file_path = save_uploaded_pdf(file, paper.id)
    paper.file_path = file_path
    db.commit()

    # Synchronous ingestion for simplicity (can be moved to a background
    # task / queue later if PDFs are large or numerous).
    try:
        ingest_paper(db, paper)
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Ingestion failed: {exc}"
        ) from exc

    return UploadResponse(
        paper_id=paper.id,
        filename=paper.filename,
        status=paper.status,
        num_pages=paper.num_pages,
        num_chunks=paper.num_chunks,
        num_images=paper.num_images,
    )


@router.get("", response_model=list[PaperListItem])
def list_papers(db: Session = Depends(get_db)):
    """Return all papers with summary info, most recently uploaded first."""
    papers = db.query(Paper).order_by(Paper.upload_date.desc()).all()
    return papers


@router.get("/{paper_id}", response_model=PaperDetailOut)
def get_paper(paper_id: str, db: Session = Depends(get_db)):
    """Return full detail for a single paper, including extracted images."""
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@router.delete("/{paper_id}")
def delete_paper(paper_id: str, db: Session = Depends(get_db)):
    """Delete a paper, its image records, and its vector chunks."""
    from services.vector_store import get_vector_store

    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")

    get_vector_store().delete_paper(paper_id)
    db.delete(paper)
    db.commit()

    return {"detail": "Paper deleted", "paper_id": paper_id}