from pathlib import Path

from app.services.feedback_engine import generate_feedback
from app.services.jd_analyzer import analyze_job_description
from app.services.matcher import match_resume_to_job
from app.services.nlp_processor import analyze_content_quality
from app.services.resume_parser import parse_resume_file
from app.services.scoring_engine import calculate_scores
from app.services.section_detector import detect_sections
from app.services.skills_extractor import extract_resume_skills


def run_resume_analysis_pipeline(
    file_path: Path,
    file_type: str,
    target_job_role: str | None = None,
    job_description: str | None = None,
    scoring_weights: dict[str, float] | None = None,
    enable_llm: bool = False,
    openai_api_key: str = "",
) -> dict:
    """
    Execute the complete resume parsing, NLP, matching, scoring, and feedback pipeline.
    Returns structured analysis data without retaining raw resume text or PII.
    """
    parsed = parse_resume_file(file_path, file_type)

    prelim_sections = detect_sections(parsed.normalized_text, parsed.lines)
    skills_result = extract_resume_skills(
        parsed.normalized_text, prelim_sections.section_texts
    )

    section_result = detect_sections(
        parsed.normalized_text,
        parsed.lines,
        extracted_soft_skills=skills_result.soft_skills,
    )

    quality_metrics = analyze_content_quality(parsed.normalized_text, parsed.lines)
    quality_metrics["page_count"] = parsed.page_count

    analyzed_jd = analyze_job_description(job_description, target_job_role)

    match_result = match_resume_to_job(
        normalized_resume_text=parsed.normalized_text,
        resume_skills=skills_result,
        analyzed_jd=analyzed_jd,
        section_texts=section_result.section_texts,
        raw_job_description=job_description,
    )

    score_result = calculate_scores(
        section_completeness_pct=section_result.completeness_pct,
        keyword_coverage_pct=match_result.keyword_coverage_pct,
        skills_match_pct=match_result.skills_match_pct,
        content_quality_score=quality_metrics["quality_score"],
        has_job_description=analyzed_jd.has_job_description,
        weights=scoring_weights,
    )

    feedback = generate_feedback(
        section_result=section_result,
        skills_result=skills_result,
        analyzed_jd=analyzed_jd,
        match_result=match_result,
        quality_metrics=quality_metrics,
        enable_llm=enable_llm,
        openai_api_key=openai_api_key,
    )

    experience_indicators = dict(match_result.experience_indicators)
    experience_indicators["feedback_mode"] = feedback.feedback_mode

    return {
        "target_job_role": analyzed_jd.target_job_role or None,
        "has_job_description": analyzed_jd.has_job_description,
        "overall_score": score_result.overall_score,
        "section_completeness_pct": score_result.section_completeness_pct,
        "job_match_pct": score_result.job_match_pct,
        "skills_match_pct": score_result.skills_match_pct,
        "score_breakdown": score_result.score_breakdown,
        "detected_sections": section_result.sections_status,
        "extracted_skills": {
            "all_skills": skills_result.all_skills,
            "technical_skills": skills_result.technical_skills,
            "soft_skills": skills_result.soft_skills,
            "by_category": skills_result.by_category,
            "evidence_map": skills_result.evidence_map,
        },
        "matched_keywords": match_result.matched_keywords,
        "missing_keywords": match_result.missing_keywords,
        "matched_skills": match_result.matched_skills,
        "missing_skills": match_result.missing_skills,
        "strengths": feedback.strengths,
        "weaknesses": feedback.weaknesses,
        "recommendations": feedback.recommendations,
        "checklist": feedback.checklist,
        "quality_metrics": quality_metrics,
        "experience_indicators": experience_indicators,
    }
