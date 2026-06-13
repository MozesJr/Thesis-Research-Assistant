"""RAG QA service: retrieve relevant chunks across papers and generate
an answer via LLM, with citations (paper title + page)."""
import json
import logging

from sqlalchemy.orm import Session

from models.paper import Paper
from services.llm_service import get_llm_service
from services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

_DEFAULT_TOP_K = 6
_MAX_CONTEXT_CHARS_PER_CHUNK = 1200


_SYSTEM_PROMPT = """You are a research assistant helping a graduate student answer \
questions about a collection of academic papers (related to Adaptive Multimodal \
RAG / AM-RAG, RAG, and Outlier Detection research).

You will be given a set of context excerpts, each tagged with a [n] marker, the \
paper title, and the page number it came from. Use ONLY this context to answer \
the question. If the context is insufficient, say so honestly.

Rules:
- Write the answer in clear, well-organized prose (or bullet points if comparing \
multiple papers/methods).
- When you use information from a specific excerpt, cite it inline using its \
marker, e.g. "... uses XGBoost for outlier detection [2]."
- You may cite multiple markers for a single claim, e.g. "[1][3]".
- Do not fabricate citations or information not present in the context.
- Answer in the same language as the question (Indonesian or English)."""


def _build_context_block(retrieved: dict, papers_by_id: dict[str, Paper]) -> tuple[str, list[dict]]:
    """
    Build the numbered context string for the LLM prompt, plus a list of
    citation metadata (one entry per [n] marker) for the API response.
    """
    documents = retrieved.get("documents", [[]])[0]
    metadatas = retrieved.get("metadatas", [[]])[0]

    context_parts: list[str] = []
    citations: list[dict] = []

    for i, (doc_text, meta) in enumerate(zip(documents, metadatas), start=1):
        paper_id = meta.get("paper_id")
        page = meta.get("page")
        section = meta.get("section", "Unknown")

        paper = papers_by_id.get(paper_id)
        title = (paper.title if paper and paper.title else paper.filename) if paper else "Unknown paper"

        snippet = doc_text.strip()[:_MAX_CONTEXT_CHARS_PER_CHUNK]

        context_parts.append(
            f"[{i}] Paper: \"{title}\" | Page: {page} | Section: {section}\n{snippet}"
        )

        citations.append(
            {
                "marker": i,
                "paper_id": paper_id,
                "title": title,
                "page": page,
                "section": section,
            }
        )

    return "\n\n".join(context_parts), citations


def answer_question(
    db: Session,
    question: str,
    top_k: int = _DEFAULT_TOP_K,
    paper_id: str | None = None,
) -> dict:
    """
    Run RAG over indexed paper chunks to answer a cross-paper question.

    Args:
        db: database session.
        question: the user's natural-language question.
        top_k: number of chunks to retrieve.
        paper_id: optionally restrict retrieval to a single paper.

    Returns:
        dict with keys: "answer" (str), "citations" (list of citation dicts),
        and "has_context" (bool).
    """
    vector_store = get_vector_store()
    retrieved = vector_store.query(query_text=question, n_results=top_k, paper_id=paper_id)

    documents = retrieved.get("documents", [[]])[0]
    if not documents:
        return {
            "answer": "Belum ada paper yang terindex, atau tidak ditemukan konteks yang relevan untuk pertanyaan ini.",
            "citations": [],
            "has_context": False,
        }

    # Fetch all referenced papers in one query for title lookup
    metadatas = retrieved.get("metadatas", [[]])[0]
    paper_ids = list({m.get("paper_id") for m in metadatas if m.get("paper_id")})
    papers = db.query(Paper).filter(Paper.id.in_(paper_ids)).all()
    papers_by_id = {p.id: p for p in papers}

    context_block, citations = _build_context_block(retrieved, papers_by_id)

    user_prompt = (
        f"Context excerpts:\n\n{context_block}\n\n"
        f"Question: {question}\n\n"
        f"Answer the question using the context above, citing markers like [1], [2] inline."
    )

    llm = get_llm_service()
    try:
        answer_text = llm.complete(_SYSTEM_PROMPT, user_prompt, max_tokens=1024)
    except Exception as exc:
        logger.exception("LLM call failed during chat QA")
        raise

    return {
        "answer": answer_text.strip(),
        "citations": citations,
        "has_context": True,
    }