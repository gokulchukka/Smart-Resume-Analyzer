import re
from dataclasses import dataclass

from app.services.nlp_processor import STRONG_ACTION_VERBS
from app.services.skills_catalog import load_skills_catalog


@dataclass
class SkillExtractionResult:
    all_skills: list[str]
    technical_skills: list[str]
    soft_skills: list[str]
    by_category: dict[str, list[str]]
    evidence_map: dict[str, dict]


# Single-character or highly ambiguous aliases require stricter casing/boundary handling
_CASE_SENSITIVE_SHORT_TERMS = {"C", "R", "Go"}


def _compile_term_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term)
    # Single-character or highly ambiguous short terms need stricter boundary rules
    if term == "C":
        # Avoid matching C.V., Option C, or C++/C#; require tech list/boundary context
        return re.compile(r"(?:(?<=^)|(?<=[\s,/(]))C(?![A-Za-z0-9_+.#-])")
    if term == "R":
        # Avoid matching R&D or H.R.; require standalone list/skill boundary
        return re.compile(r"(?:(?<=^)|(?<=[\s,/(]))R(?![A-Za-z0-9_+.#&-])")
    if term == "Go":
        # Avoid matching English prose like "Go live" or "Go to market"
        return re.compile(
            r"(?:(?<=^)|(?<=[\s,/(]))Go(?=(?:[\s,/;)]|$))(?!(?:\s+(?:to|live|for|with|from|into|back|through|ahead|forward|beyond|above|over|on|in|up|down|out|away)\b))"
        )
    flags = 0 if term in _CASE_SENSITIVE_SHORT_TERMS else re.IGNORECASE
    return re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])", flags)


def find_skills_in_text(text: str, catalog: dict[str, dict] | None = None) -> list[dict]:
    """Find canonical skills and their matched categories in a block of text."""
    if not text:
        return []
    catalog = catalog or load_skills_catalog()
    found: list[dict] = []

    for canonical, meta in catalog.items():
        terms = [canonical] + list(meta.get("aliases", []))
        matched_term = None
        for term in terms:
            pattern = _compile_term_pattern(term)
            if pattern.search(text):
                matched_term = term
                break
        if matched_term:
            found.append(
                {
                    "skill": canonical,
                    "category": meta["category"],
                    "matched_as": matched_term,
                }
            )
    return found


def extract_resume_skills(
    normalized_text: str,
    section_texts: dict[str, str] | None = None,
) -> SkillExtractionResult:
    """
    Extract canonical technical & soft skills from the resume and assess whether
    each skill is backed by Experience/Project context vs merely listed in a skills section.
    """
    catalog = load_skills_catalog()
    matches = find_skills_in_text(normalized_text, catalog)

    section_texts = section_texts or {}
    experience_text = "\n".join(
        [
            section_texts.get("work_experience", ""),
            section_texts.get("projects", ""),
        ]
    ).strip()
    skills_section_text = "\n".join(
        [
            section_texts.get("technical_skills", ""),
            section_texts.get("soft_skills", ""),
        ]
    ).strip()

    exp_matches = (
        {m["skill"] for m in find_skills_in_text(experience_text, catalog)}
        if experience_text
        else set()
    )
    listed_matches = (
        {m["skill"] for m in find_skills_in_text(skills_section_text, catalog)}
        if skills_section_text
        else set()
    )

    exp_lines = [line.strip() for line in experience_text.split("\n") if line.strip()]

    all_skills: list[str] = []
    technical_skills: list[str] = []
    soft_skills: list[str] = []
    by_category: dict[str, list[str]] = {}
    evidence_map: dict[str, dict] = {}

    for item in matches:
        skill = item["skill"]
        category = item["category"]
        all_skills.append(skill)
        if category == "Soft Skills":
            soft_skills.append(skill)
        else:
            technical_skills.append(skill)
        by_category.setdefault(category, []).append(skill)

        in_experience = skill in exp_matches
        in_skills_list = skill in listed_matches

        # Check if skill appears in a line with an action verb in Experience/Projects
        has_action_context = False
        if in_experience:
            terms = [skill] + list(catalog[skill].get("aliases", []))
            for line in exp_lines:
                if any(_compile_term_pattern(t).search(line) for t in terms):
                    line_words = {
                        w.strip(".,:;!?()").lower() for w in line.split()
                    }
                    if line_words & STRONG_ACTION_VERBS:
                        has_action_context = True
                        break

        if in_experience and has_action_context:
            evidence_level = "demonstrated"
        elif in_experience:
            evidence_level = "mentioned_in_experience"
        elif in_skills_list:
            evidence_level = "listed_only"
        else:
            evidence_level = "mentioned_in_resume"

        evidence_map[skill] = {
            "category": category,
            "evidence_level": evidence_level,
            "in_experience_or_projects": in_experience,
            "in_skills_section": in_skills_list,
        }

    return SkillExtractionResult(
        all_skills=sorted(all_skills),
        technical_skills=sorted(technical_skills),
        soft_skills=sorted(soft_skills),
        by_category={k: sorted(v) for k, v in sorted(by_category.items())},
        evidence_map=evidence_map,
    )
