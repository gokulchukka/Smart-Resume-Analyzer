from collections import Counter
import tempfile
from flask import Blueprint, current_app, jsonify, request, send_file
from sqlalchemy.exc import SQLAlchemyError

from app.models import AnalysisRecommendation, ResumeAnalysis, db
from app.services.analyzer_pipeline import run_resume_analysis_pipeline
from app.services.file_validator import FileValidationError, validate_and_stage_upload
from app.services.report_generator import generate_analysis_pdf
from app.services.resume_parser import ResumeParsingError
from app.utils.security import is_valid_uuid

analyses_bp = Blueprint("analyses", __name__)


def _resolve_scoring_weights() -> dict[str, float]:
    """Allow optional per-request weight overrides while defaulting to app config."""
    defaults = dict(current_app.config["SCORING_WEIGHTS"])
    form = request.form
    keys = {
        "section_completeness": "weight_section_completeness",
        "keyword_alignment": "weight_keyword_alignment",
        "skills_alignment": "weight_skills_alignment",
        "content_quality": "weight_content_quality",
    }
    if not any(field in form for field in keys.values()):
        return defaults

    custom: dict[str, float] = {}
    for target_key, field_name in keys.items():
        raw = form.get(field_name)
        if raw is None or raw == "":
            custom[target_key] = defaults[target_key]
            continue
        try:
            val = float(raw)
        except ValueError as exc:
            raise FileValidationError(
                f"Invalid numeric weight for '{field_name}'.", status_code=400
            ) from exc
        if val < 0 or val > 100:
            raise FileValidationError(
                f"Weight '{field_name}' must be between 0 and 100.", status_code=400
            )
        custom[target_key] = val

    if sum(custom.values()) <= 0:
        raise FileValidationError(
            "Scoring weights must sum to a positive number.", status_code=400
        )
    return custom


@analyses_bp.route("/api/analyze", methods=["POST"])
def analyze_resume():
    """Upload a PDF/DOCX resume, run NLP & scoring pipeline, persist results, and clean up temp file."""
    uploaded_file = request.files.get("file") or request.files.get("resume")
    target_job_role = (request.form.get("target_job_role") or "").strip()[:200]
    job_description = (request.form.get("job_description") or "").strip()

    if len(job_description) > 30000:
        return (
            jsonify(
                {
                    "error": "Job description is too long (maximum 30,000 characters)."
                }
            ),
            400,
        )

    staged = None
    try:
        weights = _resolve_scoring_weights()

        with tempfile.TemporaryDirectory(prefix="sra_upload_") as temp_dir:
            staged = validate_and_stage_upload(
                file_storage=uploaded_file,
                temp_dir=temp_dir,
                allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
                max_size_bytes=current_app.config["MAX_UPLOAD_SIZE_BYTES"],
            )

            result = run_resume_analysis_pipeline(
                file_path=staged.temp_path,
                file_type=staged.extension,
                target_job_role=target_job_role,
                job_description=job_description,
                scoring_weights=weights,
                enable_llm=bool(current_app.config.get("ENABLE_LLM_FEEDBACK")),
                openai_api_key=current_app.config.get("OPENAI_API_KEY", ""),
            )

        analysis = ResumeAnalysis(
            filename=staged.display_filename,
            file_type=staged.extension,
            file_size_bytes=staged.file_size_bytes,
            target_job_role=result["target_job_role"],
            has_job_description=result["has_job_description"],
            overall_score=result["overall_score"],
            section_completeness_pct=result["section_completeness_pct"],
            job_match_pct=result["job_match_pct"],
            skills_match_pct=result["skills_match_pct"],
            score_breakdown=result["score_breakdown"],
            detected_sections=result["detected_sections"],
            extracted_skills=result["extracted_skills"],
            matched_keywords=result["matched_keywords"],
            missing_keywords=result["missing_keywords"],
            strengths=result["strengths"],
            weaknesses=result["weaknesses"],
            checklist=result["checklist"],
            quality_metrics=result["quality_metrics"],
            experience_indicators={
                **result["experience_indicators"],
                "matched_skills": result["matched_skills"],
                "missing_skills": result["missing_skills"],
            },
        )

        for idx, rec in enumerate(result["recommendations"]):
            analysis.recommendations.append(
                AnalysisRecommendation(
                    category=rec["category"],
                    priority=rec["priority"],
                    title=rec["title"],
                    description=rec["description"],
                    action_item=rec["action_item"],
                    sort_order=idx,
                )
            )

        db.session.add(analysis)
        db.session.commit()

        return jsonify({"analysis": analysis.to_dict()}), 201

    except FileValidationError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    except ResumeParsingError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.error("Database error while saving resume analysis")
        return jsonify({"error": "Failed to save analysis results."}), 500
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Unexpected error during resume analysis")
        return (
            jsonify({"error": "An unexpected error occurred while analyzing the resume."}),
            500,
        )


@analyses_bp.route("/api/analyses", methods=["GET"])
def list_analyses():
    """List saved resume analyses ordered newest-first alongside aggregate dashboard statistics."""
    try:
        records = ResumeAnalysis.query.order_by(ResumeAnalysis.created_at.desc()).all()
        summaries = [item.to_summary_dict() for item in records]

        total = len(records)
        avg_score = (
            round(sum(r.overall_score for r in records) / total, 1) if total else 0.0
        )
        best_score = round(max((r.overall_score for r in records), default=0.0), 1)

        skill_counter: Counter[str] = Counter()
        for r in records:
            for skill in (r.extracted_skills or {}).get("all_skills", []):
                skill_counter[skill] += 1

        top_skills = [
            {"skill": skill, "count": count}
            for skill, count in skill_counter.most_common(10)
        ]

        return (
            jsonify(
                {
                    "analyses": summaries,
                    "stats": {
                        "total_analyses": total,
                        "average_score": avg_score,
                        "best_score": best_score,
                        "top_skills": top_skills,
                    },
                }
            ),
            200,
        )
    except SQLAlchemyError:
        current_app.logger.error("Database error while fetching analyses")
        return jsonify({"error": "Failed to retrieve analysis history."}), 500


@analyses_bp.route("/api/analyses/<analysis_id>", methods=["GET"])
def get_analysis(analysis_id: str):
    """Retrieve full detailed analysis report by ID."""
    if not is_valid_uuid(analysis_id):
        return jsonify({"error": "Invalid analysis ID format."}), 400

    record = db.session.get(ResumeAnalysis, analysis_id)
    if record is None:
        return jsonify({"error": "Analysis not found."}), 404

    return jsonify({"analysis": record.to_dict()}), 200


@analyses_bp.route("/api/analyses/<analysis_id>", methods=["DELETE"])
def delete_analysis(analysis_id: str):
    """Delete a saved analysis and its child recommendations."""
    if not is_valid_uuid(analysis_id):
        return jsonify({"error": "Invalid analysis ID format."}), 400

    record = db.session.get(ResumeAnalysis, analysis_id)
    if record is None:
        return jsonify({"error": "Analysis not found."}), 404

    try:
        db.session.delete(record)
        db.session.commit()
        return jsonify({"message": "Analysis deleted successfully.", "id": analysis_id}), 200
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.error("Database error while deleting analysis %s", analysis_id)
        return jsonify({"error": "Failed to delete analysis."}), 500


@analyses_bp.route("/api/analyses/<analysis_id>/report", methods=["GET"])
def download_analysis_report(analysis_id: str):
    """Generate and stream a downloadable PDF report for an analysis."""
    if not is_valid_uuid(analysis_id):
        return jsonify({"error": "Invalid analysis ID format."}), 400

    record = db.session.get(ResumeAnalysis, analysis_id)
    if record is None:
        return jsonify({"error": "Analysis not found."}), 404

    try:
        pdf_buffer = generate_analysis_pdf(record.to_dict())
        safe_stem = record.filename.rsplit(".", 1)[0] or "resume"
        download_name = f"analysis-report-{safe_stem}.pdf"
        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=download_name,
        )
    except Exception:
        current_app.logger.exception("Error generating PDF report for %s", analysis_id)
        return jsonify({"error": "Failed to generate PDF report."}), 500
