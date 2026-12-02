from datetime import datetime, timezone
from flask import Blueprint, current_app, jsonify
from sqlalchemy import text

from app.models import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health_check():
    """Return service and database connectivity health status."""
    db_status = "connected"
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    return (
        jsonify(
            {
                "status": "ok" if db_status == "connected" else "degraded",
                "service": "Smart Resume Analyzer API",
                "database": db_status,
                "max_upload_size_mb": current_app.config["MAX_UPLOAD_SIZE_MB"],
                "llm_enabled": bool(
                    current_app.config.get("ENABLE_LLM_FEEDBACK")
                    and current_app.config.get("OPENAI_API_KEY")
                ),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ),
        200 if db_status == "connected" else 503,
    )
