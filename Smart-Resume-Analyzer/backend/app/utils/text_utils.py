import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize extracted document text:
    - Unicode NFKC normalization
    - Normalize line endings and bullets
    - Collapse horizontal whitespace while keeping logical line breaks
    - Collapse excessive blank lines
    """
    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x00", " ").replace("\u00a0", " ")

    # Normalize common bullet characters to '- '
    text = re.sub(r"^[\s]*[•●▪▫◦‣⁃–—*]+[\s]+", "- ", text, flags=re.MULTILINE)

    lines = []
    for raw_line in text.split("\n"):
        cleaned_line = re.sub(r"[ \t\f\v]+", " ", raw_line).strip()
        lines.append(cleaned_line)

    normalized = "\n".join(lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized.strip()


def split_lines(text: str) -> list[str]:
    """Return non-empty trimmed lines from normalized text."""
    if not text:
        return []
    return [line.strip() for line in text.split("\n") if line.strip()]


def count_words(text: str) -> int:
    """Count alphanumeric word tokens in text."""
    if not text:
        return 0
    return len(re.findall(r"\b[A-Za-z0-9][A-Za-z0-9+#.-]*\b", text))
