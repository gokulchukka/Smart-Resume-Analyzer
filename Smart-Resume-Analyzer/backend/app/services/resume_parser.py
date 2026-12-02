from dataclasses import dataclass
from pathlib import Path
import fitz  # PyMuPDF
from docx import Document

from app.utils.text_utils import count_words, normalize_text, split_lines


class ResumeParsingError(Exception):
    """Raised when a document cannot be parsed or contains no extractable text."""

    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass
class ParsedResume:
    raw_text: str
    normalized_text: str
    lines: list[str]
    file_type: str
    page_count: int
    word_count: int
    char_count: int


def _extract_pdf_text(file_path: Path) -> tuple[str, int]:
    try:
        doc = fitz.open(str(file_path))
    except Exception as exc:
        raise ResumeParsingError(
            "Unable to open PDF document. The file may be corrupted or encrypted."
        ) from exc

    try:
        if doc.needs_pass:
            raise ResumeParsingError(
                "Password-protected PDF files are not supported. Please upload an unlocked PDF."
            )
        page_count = len(doc)
        if page_count == 0:
            raise ResumeParsingError("The uploaded PDF contains no pages.")

        pages_text = []
        for page in doc:
            text = page.get_text("text")
            if text:
                pages_text.append(text)
        return "\n".join(pages_text), page_count
    finally:
        doc.close()


def _extract_docx_text(file_path: Path) -> tuple[str, int]:
    try:
        doc = Document(str(file_path))
    except Exception as exc:
        raise ResumeParsingError(
            "Unable to read DOCX document. The file may be corrupted."
        ) from exc

    blocks: list[str] = []
    for paragraph in doc.paragraphs:
        if paragraph.text and paragraph.text.strip():
            text = paragraph.text.strip()
            style_name = (paragraph.style.name if paragraph.style else "") or ""
            p_pr = getattr(paragraph._p, "pPr", None)
            has_num_pr = p_pr is not None and getattr(p_pr, "numPr", None) is not None
            is_list = "list" in style_name.lower() or "bullet" in style_name.lower() or has_num_pr
            if is_list and not text.startswith(("-", "•", "*")):
                text = f"- {text}"
            blocks.append(text)

    # Many modern resume templates use borderless tables for layout
    for table in doc.tables:
        for row in table.rows:
            row_cells = [
                cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()
            ]
            # Deduplicate merged cells repeating identical text in a row
            unique_cells = list(dict.fromkeys(row_cells))
            if unique_cells:
                blocks.append(" | ".join(unique_cells))

    combined = "\n".join(blocks)
    # Approximate page count for DOCX based on word density (~450 words/page)
    approx_pages = max(1, (count_words(combined) + 449) // 450) if combined.strip() else 1
    return combined, approx_pages


def parse_resume_file(file_path: Path, file_type: str) -> ParsedResume:
    """Extract and normalize text from a validated PDF or DOCX file."""
    ext = file_type.lower().lstrip(".")
    if ext == "pdf":
        raw_text, page_count = _extract_pdf_text(file_path)
    elif ext == "docx":
        raw_text, page_count = _extract_docx_text(file_path)
    else:
        raise ResumeParsingError(f"Unsupported file format: {file_type}", status_code=415)

    normalized = normalize_text(raw_text)
    if len(normalized) < 30 or count_words(normalized) < 5:
        raise ResumeParsingError(
            "No readable text could be extracted from this document. "
            "If this is a scanned image-based PDF, please upload a text-based PDF or DOCX."
        )

    lines = split_lines(normalized)
    return ParsedResume(
        raw_text=raw_text,
        normalized_text=normalized,
        lines=lines,
        file_type=ext,
        page_count=page_count,
        word_count=count_words(normalized),
        char_count=len(normalized),
    )
