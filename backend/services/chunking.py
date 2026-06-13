"""Chunk extracted PDF text into overlapping chunks with page/section metadata."""
from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import settings
from services.pdf_extractor import ExtractedPDF


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    page: int
    section: str
    chunk_index: int  # index within the whole paper


# Heuristic patterns for common academic paper section headers.
_SECTION_KEYWORDS = [
    "abstract",
    "introduction",
    "related work",
    "literature review",
    "background",
    "methodology",
    "method",
    "methods",
    "approach",
    "experiment",
    "experiments",
    "experimental setup",
    "results",
    "result and discussion",
    "results and discussion",
    "discussion",
    "evaluation",
    "conclusion",
    "conclusions",
    "future work",
    "references",
    "acknowledgment",
    "acknowledgments",
    "appendix",
]


def _detect_section(line: str) -> str | None:
    """Detect if a line looks like a section heading; return normalized name."""
    stripped = line.strip()
    if not stripped or len(stripped) > 80:
        return None

    # Strip common numbering prefixes, e.g. "1.", "I.", "3.2"
    cleaned = stripped
    for sep in (".", " "):
        parts = cleaned.split(sep, 1)
        if len(parts) == 2 and parts[0].replace(".", "").isalnum() and len(parts[0]) <= 5:
            cleaned = parts[1].strip()
            break

    lowered = cleaned.lower().strip(":").strip()

    for keyword in _SECTION_KEYWORDS:
        if lowered == keyword or lowered.startswith(keyword):
            return cleaned.strip(":").strip().title()

    return None


def chunk_extracted_pdf(extracted: ExtractedPDF, paper_id: str) -> list[TextChunk]:
    """
    Split each page's text into chunks, tracking the current detected section
    and page number as metadata for each chunk.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[TextChunk] = []
    chunk_counter = 0
    current_section = "Unknown"

    for page in extracted.pages:
        if not page.text.strip():
            continue

        # Detect section headers within this page to update current_section
        for line in page.text.splitlines():
            detected = _detect_section(line)
            if detected:
                current_section = detected

        page_section = current_section
        for line in page.text.splitlines():
            detected = _detect_section(line)
            if detected:
                page_section = detected
                break  # use the first/topmost section heading found on this page

        for piece in splitter.split_text(page.text):
            piece = piece.strip()
            if not piece:
                continue

            chunks.append(
                TextChunk(
                    chunk_id=f"{paper_id}_p{page.page_number}_c{chunk_counter}",
                    text=piece,
                    page=page.page_number,
                    section=page_section,
                    chunk_index=chunk_counter,
                )
            )
            chunk_counter += 1

    return chunks