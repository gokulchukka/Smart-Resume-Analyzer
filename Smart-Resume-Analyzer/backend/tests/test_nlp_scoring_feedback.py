from app.services.feedback_engine import generate_feedback
from app.services.jd_analyzer import analyze_job_description
from app.services.matcher import match_resume_to_job
from app.services.nlp_processor import analyze_content_quality
from app.services.scoring_engine import calculate_scores
from app.services.section_detector import detect_sections
from app.services.skills_extractor import extract_resume_skills
from app.utils.text_utils import normalize_text, split_lines
from tests.conftest import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME_TEXT


def test_section_detection_identifies_all_nine_sections():
    norm = normalize_text(SAMPLE_RESUME_TEXT)
    lines = split_lines(norm)
    prelim = detect_sections(norm, lines)
    skills = extract_resume_skills(norm, prelim.section_texts)
    final_sections = detect_sections(norm, lines, extracted_soft_skills=skills.soft_skills)

    assert final_sections.completeness_pct == 100.0
    for key in (
        "contact_information",
        "professional_summary",
        "education",
        "technical_skills",
        "soft_skills",
        "work_experience",
        "projects",
        "certifications",
        "achievements",
    ):
        assert final_sections.sections_status[key]["detected"] is True


def test_skill_synonym_mapping_and_proficiency_context():
    text = """
    Professional Summary
    Backend developer.

    Technical Skills
    js, postgres, k8s, tf

    Work Experience
    - Engineered REST APIs with py and Flask, improving latency by 40%.
    """
    norm = normalize_text(text)
    lines = split_lines(norm)
    sec = detect_sections(norm, lines)
    skills = extract_resume_skills(norm, sec.section_texts)

    assert "JavaScript" in skills.all_skills
    assert "PostgreSQL" in skills.all_skills
    assert "Kubernetes" in skills.all_skills
    assert "TensorFlow" in skills.all_skills
    assert "Python" in skills.all_skills

    # Python was used with an action verb in Work Experience -> demonstrated
    assert skills.evidence_map["Python"]["evidence_level"] == "demonstrated"
    # Kubernetes was only listed under Technical Skills -> listed_only
    assert skills.evidence_map["Kubernetes"]["evidence_level"] == "listed_only"


def test_short_language_tokens_avoid_prose_false_positives():
    prose = "Summary\nPrepared C.V. to go live with R&D analytics roadmap and go to market launch."
    norm = normalize_text(prose)
    skills_prose = extract_resume_skills(norm)
    assert "C" not in skills_prose.all_skills
    assert "R" not in skills_prose.all_skills
    assert "Go" not in skills_prose.all_skills

    tech = "Technical Skills\nLanguages: Python, Go, C, R, C++, SQL"
    skills_tech = extract_resume_skills(normalize_text(tech))
    assert {"Python", "Go", "C", "R", "C++", "SQL"}.issubset(set(skills_tech.all_skills))


def test_jd_matching_and_scoring_with_and_without_jd():
    norm = normalize_text(SAMPLE_RESUME_TEXT)
    lines = split_lines(norm)
    sec = detect_sections(norm, lines)
    skills = extract_resume_skills(norm, sec.section_texts)
    quality = analyze_content_quality(norm, lines)

    # With JD
    jd = analyze_job_description(SAMPLE_JOB_DESCRIPTION, "Full-Stack Software Engineer")
    assert jd.has_job_description is True
    assert "Kubernetes" in jd.preferred_skills
    assert "Python" in jd.required_skills

    match_with_jd = match_resume_to_job(
        norm, skills, jd, sec.section_texts, raw_job_description=SAMPLE_JOB_DESCRIPTION
    )
    missing_names = [m["skill"] for m in match_with_jd.missing_skills]
    assert "Kubernetes" in missing_names
    assert "Redis" in missing_names
    assert match_with_jd.skills_match_pct is not None
    assert match_with_jd.experience_indicators["semantic_similarity_pct"] > 0
    assert "Backend & APIs" in match_with_jd.experience_indicators["jd_analysis"]["skills_by_category"]

    score_with_jd = calculate_scores(
        sec.completeness_pct,
        match_with_jd.keyword_coverage_pct,
        match_with_jd.skills_match_pct,
        quality["quality_score"],
        has_job_description=True,
    )
    assert 0 <= score_with_jd.overall_score <= 100
    assert score_with_jd.job_match_pct is not None
    assert "Section Completeness" in score_with_jd.score_breakdown["explanation"]

    # Without JD: job_match_pct and skills_match_pct must be None
    no_jd = analyze_job_description("", "Software Engineer")
    match_no_jd = match_resume_to_job(norm, skills, no_jd, sec.section_texts)
    score_no_jd = calculate_scores(
        sec.completeness_pct,
        match_no_jd.keyword_coverage_pct,
        match_no_jd.skills_match_pct,
        quality["quality_score"],
        has_job_description=False,
    )
    assert score_no_jd.job_match_pct is None
    assert score_no_jd.skills_match_pct is None
    assert "not calculated" in score_no_jd.score_breakdown["explanation"].lower()


def test_feedback_never_advises_fabrication_and_detects_missing_items():
    sparse_resume = """
    Alex Doe
    alex@example.com
    Skills: Python, Docker
    Education: B.Sc Computer Science
    """
    norm = normalize_text(sparse_resume)
    lines = split_lines(norm)
    sec = detect_sections(norm, lines)
    skills = extract_resume_skills(norm, sec.section_texts)
    quality = analyze_content_quality(norm, lines)
    jd = analyze_job_description(SAMPLE_JOB_DESCRIPTION, "Full-Stack Engineer")
    match_res = match_resume_to_job(norm, skills, jd, sec.section_texts)
    feedback = generate_feedback(sec, skills, jd, match_res, quality)

    titles = [r["title"] for r in feedback.recommendations]
    assert any("Summary" in t for t in titles)
    assert any("Projects" in t for t in titles)
    assert any("Missing Required Job Skills" in t for t in titles)
    # Listed-only skills trigger Evidence recommendation
    assert any("Evidence" in r["category"] for r in feedback.recommendations)
    assert feedback.feedback_mode == "nlp_rules"

    # When LLM is enabled with empty/unreachable key, it must never pretend LLM ran
    feedback_disabled_key = generate_feedback(
        sec, skills, jd, match_res, quality, enable_llm=True, openai_api_key=""
    )
    assert feedback_disabled_key.feedback_mode == "nlp_rules"
