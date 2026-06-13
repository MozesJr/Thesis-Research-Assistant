"""Extract text (per page) and images from a PDF using PyMuPDF (fitz)."""
import os
from dataclasses import dataclass, field

import fitz  # PyMuPDF


@dataclass
class ExtractedImage:
    page: int
    image_index: int
    file_path: str
    width: int
    height: int


@dataclass
class ExtractedPage:
    page_number: int  # 1-indexed
    text: str
    images: list[ExtractedImage] = field(default_factory=list)


@dataclass
class ExtractedPDF:
    num_pages: int
    pages: list[ExtractedPage]

    @property
    def all_images(self) -> list[ExtractedImage]:
        return [img for page in self.pages for img in page.images]

    @property
    def full_text(self) -> str:
        return "\n\n".join(p.text for p in self.pages if p.text.strip())


def extract_pdf(pdf_path: str, paper_id: str, image_output_dir: str) -> ExtractedPDF:
    """
    Extract text per page and embedded images from a PDF.

    Args:
        pdf_path: path to the source PDF file.
        paper_id: unique paper id, used to namespace extracted image files.
        image_output_dir: base directory where extracted images are written;
            images are saved under `{image_output_dir}/{paper_id}/`.

    Returns:
        ExtractedPDF with per-page text and a list of extracted images.
    """
    paper_image_dir = os.path.join(image_output_dir, paper_id)
    os.makedirs(paper_image_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    pages: list[ExtractedPage] = []

    try:
        for page_index in range(doc.page_count):
            page = doc.load_page(page_index)
            page_number = page_index + 1

            text = page.get_text("text")
            images = _extract_images_from_page(
                doc=doc,
                page=page,
                page_number=page_number,
                paper_id=paper_id,
                output_dir=paper_image_dir,
            )

            pages.append(
                ExtractedPage(page_number=page_number, text=text, images=images)
            )
    finally:
        doc.close()

    return ExtractedPDF(num_pages=len(pages), pages=pages)


# Skip tiny images (likely icons, bullets, decorative artifacts), not real
# diagrams/figures relevant to the research content.
_MIN_IMAGE_DIM = 80


def _extract_images_from_page(
    doc: "fitz.Document",
    page: "fitz.Page",
    page_number: int,
    paper_id: str,
    output_dir: str,
) -> list[ExtractedImage]:
    extracted: list[ExtractedImage] = []
    image_list = page.get_images(full=True)

    for img_index, img_info in enumerate(image_list):
        xref = img_info[0]

        try:
            base_image = doc.extract_image(xref)
        except Exception:
            continue

        width = base_image.get("width", 0)
        height = base_image.get("height", 0)

        if width < _MIN_IMAGE_DIM or height < _MIN_IMAGE_DIM:
            continue

        image_bytes = base_image["image"]
        ext = base_image.get("ext", "png")

        filename = f"p{page_number}_img{img_index}.{ext}"
        file_path = os.path.join(output_dir, filename)

        with open(file_path, "wb") as f:
            f.write(image_bytes)

        extracted.append(
            ExtractedImage(
                page=page_number,
                image_index=img_index,
                file_path=file_path,
                width=width,
                height=height,
            )
        )

    return extracted