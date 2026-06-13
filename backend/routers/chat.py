"""Cross-paper QA/chat endpoint using RAG with citations."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.schemas import ChatRequest, ChatResponse
from services.rag_service import answer_question

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question must not be empty")

    try:
        result = answer_question(
            db=db,
            question=request.question,
            top_k=request.top_k,
            paper_id=request.paper_id,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Chat failed: {exc}") from exc

    return ChatResponse(**result)