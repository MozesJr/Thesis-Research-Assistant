"""Literature review generator endpoint."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.schemas import LiteratureReviewRequest, LiteratureReviewResponse
from services.literature_review_service import generate_literature_review

router = APIRouter(prefix="/api", tags=["literature-review"])


@router.post("/literature-review", response_model=LiteratureReviewResponse)
def literature_review(request: LiteratureReviewRequest, db: Session = Depends(get_db)):
    if not request.paper_ids:
        raise HTTPException(status_code=400, detail="paper_ids must not be empty")

    try:
        result = generate_literature_review(db, request.paper_ids)
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Literature review generation failed: {exc}"
        ) from exc

    if not result["has_content"]:
        raise HTTPException(
            status_code=404,
            detail=f"None of the provided paper_ids were found: {request.paper_ids}",
        )

    return LiteratureReviewResponse(**result)