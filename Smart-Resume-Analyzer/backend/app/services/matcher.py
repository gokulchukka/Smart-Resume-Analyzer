import re
from dataclasses import dataclass

from app.services.jd_analyzer import AnalyzedJobDescription
from app.services.nlp_processor import (
    compute_cosine_similarity,
    get_wordnet_synonyms,
    lemmatize_token,
    tokenize_words,
)
from app.services.skills_extractor import SkillExtractionResult


@dataclass
class MatchResult:
    matched_skills: list[dict]
    missing_skills: list[dict]
    matched_keywords: list[str]
    missing_keywords: list[str]
    keyword_coverage_pct: float | None
    skills_match_pct: float | None
    experience_indicators: dict


_RESUME_YEARS_RE = re.compile(
    r"(\d+)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|building|developing|working)?",
    re.I,
)


def _term_present_in_resume(term: str, resume_lower: str, resume_lemmas: set[str]) -> bool:
    """
    Check exact phrase match, lemmatized token overlap, or WordNet semantic synonym
    overlap for single and multi-word keywords.
    """
    t_low = term.lower().strip()
    if not t_low:
        return False

    escaped = re.escape(t_low)
    if re.search(rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])", resume_lower):
        return True

    if " " not in t_low and not any(ch in t_low for ch in ("+", "#", ".", "/")):
        lemma = lemmatize_token(t_low)
        if lemma in resume_lemmas:
            return True
        # Semantic synonym fallback via WordNet when available
        if get_wordnet_synonyms(t_low) & resume_lemmas:
            return True

    parts = [p for p in t_low.split() if len(p) >= 2]
    if len(parts) == 2:
        l1, l2 = lemmatize_token(parts[0]), lemmatize_token(parts[1])
        if l1 in resume_lemmas and l2 in resume_lemmas:
            return True

    return False


def match_resume_to_job(
    normalized_resume_text: str,
    resume_skills: SkillExtractionResult,
    analyzed_jd: AnalyzedJobDescription,
    section_texts: dict[str, str],
    raw_job_description: str | None = None,
) -> MatchResult:
    """
    Compare resume content and evidence-tagged skills against job description requirements.
    Simple keyword presence in a Skills list receives partial credit rather than full proficiency credit.
    """
    resume_lower = normalized_resume_text.lower()
    resume_tokens = tokenize_words(normalized_resume_text)
    resume_lemmas = {lemmatize_token(tok) for tok in resume_tokens}

    years_mentions = [int(y) for y in _RESUME_YEARS_RE.findall(normalized_resume_text)]
    role_title_words = [
        w.lower()
        for w in re.findall(r"[A-Za-z0-9+#]+", analyzed_jd.target_job_role or "")
        if len(w) > 2
    ]
    role_title_matched = (
        any(
            re.search(rf"\b{re.escape(w)}\b", resume_lower)
            for w in role_title_words
        )
        if role_title_words
        else None
    )

    exp_text_present = bool(
        section_texts.get("work_experience", "").strip()
        or section_texts.get("projects", "").strip()
    )

    demonstrated_resume_skills = [
        skill
        for skill, info in resume_skills.evidence_map.items()
        if info["in_experience_or_projects"]
    ]
    listed_only_resume_skills = [
        skill
        for skill, info in resume_skills.evidence_map.items()
        if not info["in_experience_or_projects"]
    ]

    if not analyzed_jd.has_job_description:
        experience_indicators = {
            "has_experience_or_projects_section": exp_text_present,
            "demonstrated_skills_count": len(demonstrated_resume_skills),
            "listed_only_skills_count": len(listed_only_resume_skills),
            "years_mentioned": max(years_mentions) if years_mentions else None,
            "required_years": None,
            "role_title_alignment": role_title_matched,
            "semantic_similarity_pct": None,
            "keyword_coverage_pct": None,
            "jd_analysis": None,
            "proficiency_note": (
                "Skills supported by Work Experience or Projects context are marked as "
                "demonstrated; skills appearing only in a skills list are treated as "
                "unverified claims."
            ),
        }
        return MatchResult(
            matched_skills=[],
            missing_skills=[],
            matched_keywords=[],
            missing_keywords=[],
            keyword_coverage_pct=None,
            skills_match_pct=None,
            experience_indicators=experience_indicators,
        )

    resume_skill_set = set(resume_skills.all_skills)
    matched_skills: list[dict] = []
    missing_skills: list[dict] = []

    weighted_skill_hits = 0.0
    total_skill_weight = 0.0

    for skill in analyzed_jd.all_skills:
        is_required = skill in analyzed_jd.required_skills
        req_weight = 1.0 if is_required else 0.6
        total_skill_weight += req_weight

        if skill in resume_skill_set:
            ev = resume_skills.evidence_map.get(skill, {})
            ev_level = ev.get("evidence_level", "listed_only")
            credit = 1.0 if ev.get("in_experience_or_projects") else 0.75
            weighted_skill_hits += req_weight * credit
            matched_skills.append(
                {
                    "skill": skill,
                    "requirement_type": "required" if is_required else "preferred",
                    "evidence_level": ev_level,
                    "demonstrated_in_experience": bool(ev.get("in_experience_or_projects")),
                }
            )
        else:
            missing_skills.append(
                {
                    "skill": skill,
                    "requirement_type": "required" if is_required else "preferred",
                }
            )

    if total_skill_weight > 0:
        skills_match_pct = round((weighted_skill_hits / total_skill_weight) * 100.0, 1)
    else:
        skills_match_pct = 100.0 if resume_skills.all_skills else 0.0

    matched_keywords: list[str] = []
    missing_keywords: list[str] = []

    for kw in analyzed_jd.important_keywords:
        if kw in resume_skill_set or _term_present_in_resume(kw, resume_lower, resume_lemmas):
            matched_keywords.append(kw)
        else:
            missing_keywords.append(kw)

    total_kw = len(analyzed_jd.important_keywords)
    keyword_coverage_pct = (
        round((len(matched_keywords) / total_kw) * 100.0, 1)
        if total_kw > 0
        else 0.0
    )

    semantic_similarity_pct = (
        compute_cosine_similarity(normalized_resume_text, raw_job_description)
        if raw_job_description
        else None
    )

    demonstrated_jd_skills = [
        m["skill"] for m in matched_skills if m["demonstrated_in_experience"]
    ]

    experience_indicators = {
        "has_experience_or_projects_section": exp_text_present,
        "demonstrated_skills_count": len(demonstrated_resume_skills),
        "listed_only_skills_count": len(listed_only_resume_skills),
        "demonstrated_jd_skills_count": len(demonstrated_jd_skills),
        "years_mentioned": max(years_mentions) if years_mentions else None,
        "required_years": analyzed_jd.required_years_experience,
        "role_title_alignment": role_title_matched,
        "semantic_similarity_pct": semantic_similarity_pct,
        "keyword_coverage_pct": keyword_coverage_pct,
        "jd_analysis": {
            "required_skills": analyzed_jd.required_skills,
            "preferred_skills": analyzed_jd.preferred_skills,
            "skills_by_category": analyzed_jd.skills_by_category,
            "important_keywords_count": len(analyzed_jd.important_keywords),
            "required_years_experience": analyzed_jd.required_years_experience,
        },
        "proficiency_note": (
            "Skills verified inside Work Experience or Projects receive full alignment "
            "credit (100%); skills only listed in a Skills section receive partial credit (75%) "
            "because keyword presence alone does not prove proficiency."
        ),
    }

    return MatchResult(
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        keyword_coverage_pct=keyword_coverage_pct,
        skills_match_pct=skills_match_pct,
        experience_indicators=experience_indicators,
    )
