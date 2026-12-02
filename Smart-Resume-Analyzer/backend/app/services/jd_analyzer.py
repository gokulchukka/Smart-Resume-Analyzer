import re
from dataclasses import dataclass

from app.services.nlp_processor import extract_meaningful_terms
from app.services.skills_catalog import load_skills_catalog
from app.services.skills_extractor import find_skills_in_text
from app.utils.text_utils import normalize_text


@dataclass
class AnalyzedJobDescription:
    has_job_description: bool
    target_job_role: str
    required_skills: list[str]
    preferred_skills: list[str]
    all_skills: list[str]
    skills_by_category: dict[str, list[str]]
    important_keywords: list[str]
    required_years_experience: int | None


_PREFERRED_LINE_RE = re.compile(
    r"\b(?:preferred|nice to have|bonus|optional|plus|desirable|good to have)\b",
    re.I,
)
_YEARS_EXP_RE = re.compile(r"(\d+)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience", re.I)


def analyze_job_description(
    job_description: str | None,
    target_job_role: str | None = None,
) -> AnalyzedJobDescription:
    """
    Analyze job description and target job role to extract required/preferred
    skills, categorized terms, and high-signal keywords.
    """
    clean_role = (target_job_role or "").strip()
    clean_jd = normalize_text(job_description or "")

    if not clean_jd or len(clean_jd) < 15:
        return AnalyzedJobDescription(
            has_job_description=False,
            target_job_role=clean_role,
            required_skills=[],
            preferred_skills=[],
            all_skills=[],
            skills_by_category={},
            important_keywords=[],
            required_years_experience=None,
        )

    combined_source = f"{clean_role}\n{clean_jd}".strip()
    catalog = load_skills_catalog()

    preferred_lines: list[str] = []
    required_lines: list[str] = []
    in_preferred_section = False

    for line in clean_jd.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        if _PREFERRED_LINE_RE.search(stripped) and len(stripped.split()) <= 10:
            in_preferred_section = True
            preferred_lines.append(stripped)
            continue
        if re.search(r"\b(?:required|must have|qualifications|responsibilities)\b", stripped, re.I) and len(stripped.split()) <= 8:
            in_preferred_section = False
            required_lines.append(stripped)
            continue

        if in_preferred_section or _PREFERRED_LINE_RE.search(stripped):
            preferred_lines.append(stripped)
        else:
            required_lines.append(stripped)

    req_matches = find_skills_in_text("\n".join(required_lines) + f"\n{clean_role}", catalog)
    pref_matches = find_skills_in_text("\n".join(preferred_lines), catalog)

    required_skills = sorted({m["skill"] for m in req_matches})
    preferred_skills = sorted({m["skill"] for m in pref_matches if m["skill"] not in required_skills})
    all_skills = sorted(set(required_skills) | set(preferred_skills))

    skills_by_category: dict[str, list[str]] = {}
    for m in req_matches + pref_matches:
        cat = m["category"]
        if m["skill"] not in skills_by_category.get(cat, []):
            skills_by_category.setdefault(cat, []).append(m["skill"])
    skills_by_category = {k: sorted(v) for k, v in sorted(skills_by_category.items())}

    # Extract domain keywords (combining canonical skills + salient NLP terms)
    nlp_terms = extract_meaningful_terms(combined_source, max_terms=30)

    # Deduplicate case-insensitively, keeping canonical skill names first
    keywords: list[str] = []
    seen_lower: set[str] = set()
    for skill in all_skills:
        low = skill.lower()
        if low not in seen_lower:
            seen_lower.add(low)
            keywords.append(skill)

    # Add role title words if meaningful
    for term in nlp_terms:
        low = term.lower()
        # Skip single terms already represented inside a multi-word canonical skill
        if low in seen_lower:
            continue
        if any(low == s.lower() for s in all_skills):
            continue
        seen_lower.add(low)
        keywords.append(term)
        if len(keywords) >= 35:
            break

    years_matches = [int(y) for y in _YEARS_EXP_RE.findall(clean_jd)]
    req_years = min(years_matches) if years_matches else None

    return AnalyzedJobDescription(
        has_job_description=True,
        target_job_role=clean_role,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        all_skills=all_skills,
        skills_by_category=skills_by_category,
        important_keywords=keywords,
        required_years_experience=req_years,
    )
