"""Extract structured paper metadata (title, authors, year, abstract, etc.)
from the first pages of a PDF using an LLM, validated with Pydantic.
"""
import logging

from pydantic import BaseModel, Field, ValidationError

from services.llm_service import get_llm_service
from services.pdf_extractor import ExtractedPDF

logger = logging.getLogger(__name__)

# How many leading pages to feed the LLM. Abstract/authors/title/methods
# usually fit within the first 2-3 pages of an academic paper.
_NUM_PAGES_FOR_METADATA = 3
_MAX_CHARS_PER_PAGE = 4000


class PaperMetadata(BaseModel):
    """Structured metadata extracted from a paper's opening pages."""

    title: str = Field(default="", description="Full title of the paper")
    authors: list[str] = Field(default_factory=list, description="List of author names")
    year: int | None = Field(default=None, description="Publication year, if found")
    abstract: str = Field(default="", description="Abstract text")
    methods: str = Field(default="", description="Brief description of methods/approach used")
    dataset: str = Field(default="", description="Dataset(s) used, if mentioned")
    key_findings: str = Field(default="", description="Main results/findings, if discernible from opening pages")
    summary: str = Field(default="", description="One-paragraph plain-language summary of the paper")


_SYSTEM_PROMPT = """You are an expert research assistant that extracts structured \
metadata from academic papers. You will be given the text of the first pages of a \
paper. Extract the requested fields as accurately as possible.

Rules:
- Respond with ONLY a single valid JSON object, no markdown, no commentary.
- If a field cannot be determined from the given text, use an empty string \
("" ) for string fields, an empty list ([]) for authors, and null for year.
- "authors" must be a JSON array of author name strings.
- "year" must be an integer (e.g. 2023) or null.
- "summary" should be a concise one-paragraph summary (3-5 sentences) written \
in your own words, suitable for a literature review.
- "methods", "dataset", and "key_findings" should be brief (1-3 sentences each); \
if the opening pages don't clearly state them, give your best inference or leave empty.

Return JSON with exactly these keys: title, authors, year, abstract, methods, \
dataset, key_findings, summary."""


def _build_user_prompt(extracted: ExtractedPDF) -> str:
    pages_text = []
    for page in extracted.pages[:_NUM_PAGES_FOR_METADATA]:
        text = page.text.strip()[:_MAX_CHARS_PER_PAGE]
        if text:
            pages_text.append(f"--- Page {page.page_number} ---\n{text}")

    joined = "\n\n".join(pages_text)
    return f"Here are the opening pages of the paper:\n\n{joined}\n\nExtract the metadata as JSON."


def extract_metadata(extracted: ExtractedPDF) -> PaperMetadata:
    """
    Call the configured LLM with the paper's opening pages and parse/validate
    the response into a PaperMetadata object.

    On LLM or validation failure, returns a PaperMetadata with all-empty fields
    rather than raising, so ingestion status doesn't get blocked by metadata
    extraction issues.
    """
    llm = get_llm_service()
    user_prompt = _build_user_prompt(extracted)

    try:
        raw_json = llm.complete_json(_SYSTEM_PROMPT, user_prompt, max_tokens=1024)
        return PaperMetadata.model_validate(raw_json)
    except (ValueError, ValidationError) as exc:
        logger.warning("Metadata extraction failed, returning empty metadata: %s", exc)
        return PaperMetadata()