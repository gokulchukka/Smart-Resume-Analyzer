from io import BytesIO
from pathlib import Path
from werkzeug.datastructures import FileStorage

import pytest

from app.services.file_validator import FileValidationError, validate_and_stage_upload
from app.services.resume_parser import ResumeParsingError, parse_resume_file
from tests.conftest import SAMPLE_RESUME_TEXT, build_docx_bytes, build_pdf_bytes


def test_pdf_validation_and_extraction(tmp_path: Path):
    pdf_bytes = build_pdf_bytes(SAMPLE_RESUME_TEXT)
    fs = FileStorage(
        stream=BytesIO(pdf_bytes),
        filename="../../evil/alex_resume.pdf",
        content_type="application/pdf",
    )
    staged = validate_and_stage_upload(
        fs, tmp_path, {"pdf", "docx"}, 5 * 1024 * 1024
    )
    assert staged.display_filename == "alex_resume.pdf"
    assert staged.extension == "pdf"
    assert staged.temp_path.parent == tmp_path.resolve()

    parsed = parse_resume_file(staged.temp_path, "pdf")
    assert "Alex Morgan" in parsed.normalized_text
    assert "Python" in parsed.normalized_text
    assert parsed.word_count > 80


def test_docx_validation_and_extraction(tmp_path: Path):
    docx_bytes = build_docx_bytes(SAMPLE_RESUME_TEXT)
    fs = FileStorage(
        stream=BytesIO(docx_bytes),
        filename="resume_final.docx",
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    staged = validate_and_stage_upload(
        fs, tmp_path, {"pdf", "docx"}, 5 * 1024 * 1024
    )
    parsed = parse_resume_file(staged.temp_path, "docx")
    assert "CloudScale Labs" in parsed.normalized_text
    assert "PostgreSQL" in parsed.normalized_text


def test_reject_invalid_extension(tmp_path: Path):
    fs = FileStorage(stream=BytesIO(b"hello world"), filename="resume.exe")
    with pytest.raises(FileValidationError) as exc:
        validate_and_stage_upload(fs, tmp_path, {"pdf", "docx"}, 5 * 1024 * 1024)
    assert exc.value.status_code == 415


def test_reject_spoofed_pdf_magic_bytes(tmp_path: Path):
    fs = FileStorage(stream=BytesIO(b"Not really a PDF"), filename="fake.pdf")
    with pytest.raises(FileValidationError) as exc:
        validate_and_stage_upload(fs, tmp_path, {"pdf", "docx"}, 5 * 1024 * 1024)
    assert exc.value.status_code == 400


def test_reject_corrupted_docx(tmp_path: Path):
    fs = FileStorage(stream=BytesIO(b"PK\x03\x04corrupted"), filename="bad.docx")
    with pytest.raises(FileValidationError):
        validate_and_stage_upload(fs, tmp_path, {"pdf", "docx"}, 5 * 1024 * 1024)


def test_reject_oversized_file(tmp_path: Path):
    big_pdf = b"%PDF-1.4\n" + b"0" * (2 * 1024 * 1024)
    fs = FileStorage(stream=BytesIO(big_pdf), filename="huge.pdf")
    with pytest.raises(FileValidationError) as exc:
        validate_and_stage_upload(fs, tmp_path, {"pdf", "docx"}, 1024 * 1024)
    assert exc.value.status_code == 413


def test_empty_document_raises_parsing_error(tmp_path: Path):
    empty_pdf_bytes = build_pdf_bytes("")
    pdf_path = tmp_path / "empty.pdf"
    pdf_path.write_bytes(empty_pdf_bytes)
    with pytest.raises(ResumeParsingError):
        parse_resume_file(pdf_path, "pdf")


def test_docx_word_list_bullets_are_preserved(tmp_path: Path):
    from docx import Document
    from app.services.nlp_processor import analyze_content_quality

    doc = Document()
    doc.add_paragraph("Alex Morgan")
    doc.add_paragraph("Work Experience")
    doc.add_paragraph("Built Flask APIs serving 10,000 requests daily, reducing latency by 25%.", style="List Bullet")
    doc.add_paragraph("Automated unit tests using Pytest and Docker.", style="List Bullet")
    doc.add_paragraph("Education: B.S. Computer Science")
    docx_path = tmp_path / "bulleted.docx"
    doc.save(docx_path)

    parsed = parse_resume_file(docx_path, "docx")
    quality = analyze_content_quality(parsed.normalized_text, parsed.lines)
    assert quality["bullet_count"] >= 2
