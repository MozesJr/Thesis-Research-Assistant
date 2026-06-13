"""Generate a structured literature review draft from a set of selected papers."""
import json
import logging

from sqlalchemy.orm import Session

from models.paper import Paper
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

_MAX_KEY_FINDINGS_CHARS = 800
_MAX_ABSTRACT_CHARS = 1000


_SYSTEM_PROMPT = """You are an expert academic writing assistant helping a graduate \
student (S2/Master's, Computer Science, UGM) draft a literature review section for \
their thesis on Adaptive Multimodal RAG (AM-RAG), Retrieval-Augmented Generation, \
and/or Outlier Detection.

You will be given a list of papers with their title, authors, year, abstract, \
methods, dataset, and key findings.

Write a structured literature review draft in well-organized academic prose with \
the following sections, using Markdown headings:

## Introduction
Brief framing of the research area covered by these papers and why it matters.

## Thematic Review
Group the papers by topic, method, or approach (NOT just listing them one by one). \
Use sub-headings (###) for each theme/group you identify. Within each group, \
synthesize and compare the papers — discuss similarities, differences, strengths, \
and limitations.

## Research Gaps
Identify gaps, open problems, or limitations across the reviewed papers that \
motivate further research (especially gaps relevant to AM-RAG / multimodal RAG / \
outlier detection, if applicable).

## Conclusion
Briefly summarize the state of the field based on these papers and how it connects \
to the broader research direction.

Citation rules:
- Every time you reference a paper, cite it inline using the format [Author, Year]. \
If a paper has multiple authors, use the first author's surname followed by "et al." \
(e.g. [Smith et al., 2022]). If year is unknown, use [Author, n.d.].
- Do not fabricate citations for papers not in the provided list.
- Write in clear academic English unless the provided abstracts/summaries are \
predominantly in Indonesian, in which case write in Indonesian.
- Do not include a references list at the end; inline citations only."""


def _first_author_surname(authors: list[str]) -> str:
    if not authors:
        return "Unknown"
    first = authors[0].strip()
    # Take the last token as surname (handles "John Smith" -> "Smith")
    parts = first.split()
    return parts[-1] if parts else first


def _citation_key(paper: Paper) -> str:
    authors = _parse_authors(paper.authors)
    surname = _first_author_surname(authors)
    suffix = "et al." if len(authors) > 1 else ""
    year = str(paper.year) if paper.year else "n.d."

    if suffix:
        return f"{surname} {suffix}, {year}"
    return f"{surname}, {year}"


def _parse_authors(authors_json: str | None) -> list[str]:
    if not authors_json:
        return []
    try:
        parsed = json.loads(authors_json)
        return parsed if isinstance(parsed, list) else []
    except (json.JSONDecodeError, ValueError):
        return []


def _build_paper_block(index: int, paper: Paper) -> str:
    title = paper.title or paper.filename
    authors = _parse_authors(paper.authors)
    authors_str = ", ".join(authors) if authors else "Unknown authors"
    year = str(paper.year) if paper.year else "n.d."
    citation_key = _citation_key(paper)

    abstract = (paper.abstract or "").strip()[:_MAX_ABSTRACT_CHARS]
    methods = (paper.methods or "").strip()
    dataset = (paper.dataset or "").strip()
    key_findings = (paper.key_findings or "").strip()[:_MAX_KEY_FINDINGS_CHARS]
    summary = (paper.summary or "").strip()

    lines = [
        f"Paper {index}:",
        f"- Title: {title}",
        f"- Authors: {authors_str}",
        f"- Year: {year}",
        f"- Citation key to use: [{citation_key}]",
    ]
    if summary:
        lines.append(f"- Summary: {summary}")
    if abstract:
        lines.append(f"- Abstract: {abstract}")
    if methods:
        lines.append(f"- Methods: {methods}")
    if dataset:
        lines.append(f"- Dataset: {dataset}")
    if key_findings:
        lines.append(f"- Key findings: {key_findings}")

    return "\n".join(lines)


def generate_literature_review(db: Session, paper_ids: list[str]) -> dict:
    """
    Generate a structured literature review draft for the given papers.

    Args:
        db: database session.
        paper_ids: list of paper IDs to include (order is preserved in prompt
            but the LLM organizes them thematically, not sequentially).

    Returns:
        dict with keys:
          - "draft": str (Markdown literature review)
          - "papers": list of dicts with id, title, citation_key
          - "missing_paper_ids": list of paper_ids not found in DB
    """
    papers = db.query(Paper).filter(Paper.id.in_(paper_ids)).all()
    papers_by_id = {p.id: p for p in papers}

    ordered_papers = [papers_by_id[pid] for pid in paper_ids if pid in papers_by_id]
    missing_ids = [pid for pid in paper_ids if pid not in papers_by_id]

    if not ordered_papers:
        return {
            "draft": "",
            "papers": [],
            "missing_paper_ids": missing_ids,
            "has_content": False,
        }

    paper_blocks = [
        _build_paper_block(i, paper) for i, paper in enumerate(ordered_papers, start=1)
    ]
    papers_context = "\n\n".join(paper_blocks)

    user_prompt = (
        f"Here are the papers to review:\n\n{papers_context}\n\n"
        f"Write the literature review draft following the structure and "
        f"citation rules described."
    )

    llm = get_llm_service()
    draft = llm.complete(_SYSTEM_PROMPT, user_prompt, max_tokens=3000)

    papers_out = [
        {
            "id": p.id,
            "title": p.title or p.filename,
            "citation_key": _citation_key(p),
            "year": p.year,
            "authors": _parse_authors(p.authors),
        }
        for p in ordered_papers
    ]

    return {
        "draft": draft.strip(),
        "papers": papers_out,
        "missing_paper_ids": missing_ids,
        "has_content": True,
    }