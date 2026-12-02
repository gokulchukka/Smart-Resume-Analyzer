import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent

# Load .env from backend directory or project root if present
load_dotenv(BASE_DIR / ".env")
load_dotenv(ROOT_DIR / ".env")


def _parse_int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except (ValueError, TypeError):
        return default


def _parse_float(value: str | None, default: float) -> float:
    try:
        return float(value) if value is not None else default
    except (ValueError, TypeError):
        return default


class Config:
    """Base application configuration loaded from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32).hex()

    INSTANCE_DIR = BASE_DIR / "instance"
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    _default_db = f"sqlite:///{(INSTANCE_DIR / 'smart_resume_analyzer.db').as_posix()}"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or _default_db
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload limits
    MAX_UPLOAD_SIZE_MB = max(1, _parse_int(os.environ.get("MAX_UPLOAD_SIZE_MB"), 5))
    MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    # Allow form text fields (like JD) alongside the uploaded file
    MAX_CONTENT_LENGTH = MAX_UPLOAD_SIZE_BYTES + 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf", "docx"}

    # CORS origins
    _cors_raw = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    )
    CORS_ORIGINS = [origin.strip() for origin in _cors_raw.split(",") if origin.strip()]

    # Configurable Scoring Engine Weights (defaults: 25, 35, 25, 15)
    SCORING_WEIGHTS = {
        "section_completeness": _parse_float(
            os.environ.get("WEIGHT_SECTION_COMPLETENESS"), 25.0
        ),
        "keyword_alignment": _parse_float(
            os.environ.get("WEIGHT_KEYWORD_ALIGNMENT"), 35.0
        ),
        "skills_alignment": _parse_float(
            os.environ.get("WEIGHT_SKILLS_ALIGNMENT"), 25.0
        ),
        "content_quality": _parse_float(
            os.environ.get("WEIGHT_CONTENT_QUALITY"), 15.0
        ),
    }

    # Optional external LLM enhancement (never simulated or faked)
    ENABLE_LLM_FEEDBACK = (
        os.environ.get("ENABLE_LLM_FEEDBACK", "false").lower() == "true"
    )
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()

    # NLTK data directory (uses workspace/system cache if present)
    NLTK_DATA_DIR = os.environ.get("NLTK_DATA_DIR", str(BASE_DIR / "nltk_data"))


class TestingConfig(Config):
    """Testing configuration using isolated in-memory or temporary SQLite."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
