import zipfile
from dataclasses import dataclass
from pathlib import Path
from werkzeug.datastructures import FileStorage

from app.utils.security import generate_safe_temp_path, sanitize_display_filename


class FileValidationError(Exception):
    """Raised when an uploaded resume fails validation checks."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass
class ValidatedUpload:
    display_filename: str
    extension: str
    file_size_bytes: int
    temp_path: Path


def _validate_pdf_bytes(file_path: Path) -> None:
    """Verify PDF magic header."""
    with open(file_path, "rb") as f:
        header = f.read(1024)
    if b"%PDF-" not in header:
        raise FileValidationError(
            "The uploaded file has a .pdf extension but does not appear to be a valid PDF document."
        )


def _validate_docx_bytes(file_path: Path) -> None:
    """Verify DOCX ZIP container and required word/document.xml entry."""
    with open(file_path, "rb") as f:
        header = f.read(4)
    if header[:2] != b"PK":
        raise FileValidationError(
            "The uploaded file has a .docx extension but does not appear to be a valid DOCX archive."
        )
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            names = set(zf.namelist())
            if "word/document.xml" not in names:
                raise FileValidationError(
                    "The uploaded file is a ZIP archive, not a valid Word (.docx) document."
                )
    except zipfile.BadZipFile as exc:
        raise FileValidationError(
            "The uploaded DOCX file is corrupted or unreadable."
        ) from exc


def validate_and_stage_upload(
    file_storage: FileStorage | None,
    temp_dir: str | Path,
    allowed_extensions: set[str],
    max_size_bytes: int,
) -> ValidatedUpload:
    """
    Validate extension, size, and actual file signature, staging the file
    safely into a randomized temporary path. Caller is responsible for deleting
    temp_path in a finally block.
    """
    if file_storage is None or not file_storage.filename:
        raise FileValidationError("No resume file was provided.", status_code=400)

    display_filename = sanitize_display_filename(file_storage.filename)
    if "." not in display_filename:
        raise FileValidationError(
            "File must have a .pdf or .docx extension.", status_code=400
        )

    extension = display_filename.rsplit(".", 1)[1].lower()
    if extension not in allowed_extensions:
        allowed_str = ", ".join(sorted(f".{ext}" for ext in allowed_extensions))
        raise FileValidationError(
            f"Unsupported file type '.{extension}'. Allowed types: {allowed_str}.",
            status_code=415,
        )

    temp_path = generate_safe_temp_path(temp_dir, extension)
    try:
        file_storage.save(str(temp_path))
        file_size = temp_path.stat().st_size

        if file_size == 0:
            raise FileValidationError(
                "The uploaded file is empty (0 bytes).", status_code=400
            )

        if file_size > max_size_bytes:
            max_mb = round(max_size_bytes / (1024 * 1024), 2)
            raise FileValidationError(
                f"File exceeds the maximum allowed upload size of {max_mb} MB.",
                status_code=413,
            )

        if extension == "pdf":
            _validate_pdf_bytes(temp_path)
        elif extension == "docx":
            _validate_docx_bytes(temp_path)

        return ValidatedUpload(
            display_filename=display_filename,
            extension=extension,
            file_size_bytes=file_size,
            temp_path=temp_path,
        )
    except Exception:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)
        raise
