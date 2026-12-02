from datetime import datetime, timezone
import uuid

from app.models import db


class ResumeAnalysis(db.Model):
    """Stores metadata and structured analysis output without retaining raw resume PII."""

    __tablename__ = "resume_analyses"

    id = db.Column(
        db.String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)
    file_size_bytes = db.Column(db.Integer, nullable=False)
    target_job_role = db.Column(db.String(200), nullable=True)
    has_job_description = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    # Core scores (0 - 100); job_match_pct and skills_match_pct remain None when no JD provided
    overall_score = db.Column(db.Float, nullable=False)
    section_completeness_pct = db.Column(db.Float, nullable=False)
    job_match_pct = db.Column(db.Float, nullable=True)
    skills_match_pct = db.Column(db.Float, nullable=True)

    # Structured analysis payloads
    score_breakdown = db.Column(db.JSON, nullable=False, default=dict)
    detected_sections = db.Column(db.JSON, nullable=False, default=dict)
    extracted_skills = db.Column(db.JSON, nullable=False, default=dict)
    matched_keywords = db.Column(db.JSON, nullable=False, default=list)
    missing_keywords = db.Column(db.JSON, nullable=False, default=list)
    strengths = db.Column(db.JSON, nullable=False, default=list)
    weaknesses = db.Column(db.JSON, nullable=False, default=list)
    checklist = db.Column(db.JSON, nullable=False, default=list)
    quality_metrics = db.Column(db.JSON, nullable=False, default=dict)
    experience_indicators = db.Column(db.JSON, nullable=False, default=dict)

    recommendations = db.relationship(
        "AnalysisRecommendation",
        back_populates="analysis",
        cascade="all, delete-orphan",
        order_by="AnalysisRecommendation.sort_order",
        lazy="selectin",
    )

    def to_summary_dict(self) -> dict:
        """Compact representation for list/history and dashboard views."""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size_bytes": self.file_size_bytes,
            "target_job_role": self.target_job_role or "General Resume Evaluation",
            "has_job_description": self.has_job_description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "overall_score": round(self.overall_score, 1),
            "section_completeness_pct": round(self.section_completeness_pct, 1),
            "job_match_pct": (
                round(self.job_match_pct, 1)
                if self.job_match_pct is not None
                else None
            ),
            "skills_match_pct": (
                round(self.skills_match_pct, 1)
                if self.skills_match_pct is not None
                else None
            ),
            "matched_keywords_count": len(self.matched_keywords or []),
            "missing_keywords_count": len(self.missing_keywords or []),
            "top_skills": (self.extracted_skills or {}).get("all_skills", [])[:8],
        }

    def to_dict(self) -> dict:
        """Full representation for detailed analysis view and report generation."""
        data = self.to_summary_dict()
        data.update(
            {
                "score_breakdown": self.score_breakdown or {},
                "detected_sections": self.detected_sections or {},
                "extracted_skills": self.extracted_skills or {},
                "matched_keywords": self.matched_keywords or [],
                "missing_keywords": self.missing_keywords or [],
                "strengths": self.strengths or [],
                "weaknesses": self.weaknesses or [],
                "checklist": self.checklist or [],
                "quality_metrics": self.quality_metrics or {},
                "experience_indicators": self.experience_indicators or {},
                "recommendations": [rec.to_dict() for rec in self.recommendations],
            }
        )
        return data


class AnalysisRecommendation(db.Model):
    """Normalized actionable recommendation linked to a ResumeAnalysis."""

    __tablename__ = "analysis_recommendations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    analysis_id = db.Column(
        db.String(36),
        db.ForeignKey("resume_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category = db.Column(db.String(60), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    action_item = db.Column(db.Text, nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    analysis = db.relationship("ResumeAnalysis", back_populates="recommendations")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "priority": self.priority,
            "title": self.title,
            "description": self.description,
            "action_item": self.action_item,
        }
