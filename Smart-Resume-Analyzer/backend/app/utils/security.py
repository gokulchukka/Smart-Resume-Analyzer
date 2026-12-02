import os
import re
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

_UUID_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def sanitize_display_filename(raw_filename: str | None) -> str:
    """
    Sanitize an uploaded filename for safe storage and display.
    Strips directory components and unsafe characters to prevent path traversal.
    """
    if not raw_filename:
        return "resume"
    # Extract only the final component across POSIX and Windows separators
    basename = os.path.basename(raw_filename.replace("\\", "/"))
    cleaned = secure_filename(basename)
    if not cleaned:
        return "resume"
    return cleaned[:200]


def generate_safe_temp_path(temp_dir: str | Path, extension: str) -> Path:
    """Generate a non-guessable temporary file path confined within temp_dir."""
    base = Path(temp_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    ext = extension.lower().lstrip(".")
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    candidate = (base / safe_name).resolve()
    if candidate.parent != base:
        raise ValueError("Unsafe temporary path generated")
    return candidate


def is_valid_uuid(value: str | None) -> bool:
    """Validate UUID string format to reject malformed IDs cleanly."""
    if not value or not isinstance(value, str):
        return False
    return bool(_UUID_PATTERN.match(value.strip()))


def redact_pii_for_logging(text: str) -> str:
    """Mask emails and phone numbers before any diagnostic logging."""
    if not text:
        return ""
    masked = re.sub(
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "[EMAIL_REDACTED]",
        text,
    )
    masked = re.sub(
        r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}",
        "[PHONE_REDACTED]",
        masked,
    )
    return masked
