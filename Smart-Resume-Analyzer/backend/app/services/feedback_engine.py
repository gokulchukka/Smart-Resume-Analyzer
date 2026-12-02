from dataclasses import dataclass
import json
import urllib.error
import urllib.request

from app.services.jd_analyzer import AnalyzedJobDescription
from app.services.matcher import MatchResult
from app.services.section_detector import SectionDetectionResult
from app.services.skills_extractor import SkillExtractionResult


@dataclass
class FeedbackResult:
    strengths: list[str]
    weaknesses: list[str]
    recommendations: list[dict]
    checklist: list[dict]
    feedback_mode: str = "nlp_rules"


def _fetch_optional_llm_recommendations(
    api_key: str,
    target_role: str | None,
    section_result: SectionDetectionResult,
    match_result: MatchResult,
    quality_metrics: dict,
) -> list[dict]:
    """
    Optionally call OpenAI Chat Completions ONLY when explicitly enabled and an API key
    is configured. Sends strictly non-PII structured summary metrics (never raw resume text).
    Returns [] on any network/API error so rule-based feedback remains reliable.
    """
    if not api_key:
        return []

    summary_payload = {
        "target_role": target_role or "General Software/Professional Role",
        "missing_sections": section_result.missing_keys,
        "missing_skills": [m["skill"] for m in match_result.missing_skills[:8]],
        "listed_only_skills": [
            m["skill"]
            for m in match_result.matched_skills
            if not m.get("demonstrated_in_experience")
        ][:6],
        "word_count": quality_metrics.get("word_count"),
        "quantified_achievements_count": quality_metrics.get(
            "quantified_achievements_count"
        ),
        "action_verbs_count": quality_metrics.get("action_verbs_count"),
    }

    prompt = (
        "You are a factual career coach. Based ONLY on this structured resume audit JSON, "
        "return a JSON object with key 'recommendations' containing up to 2 concise items. "
        "Each item must have keys: category, priority ('high'|'medium'|'low'), title, description, action_item. "
        "NEVER advise inventing or exaggerating skills or experience.\n"
        f"Audit JSON: {json.dumps(summary_payload)}"
    )

    body = json.dumps(
        {
            "model": "gpt-4o-mini",
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        items = parsed.get("recommendations", [])
        validated: list[dict] = []
        for item in items[:2]:
            if all(
                k in item and isinstance(item[k], str) and item[k].strip()
                for k in ("category", "priority", "title", "description", "action_item")
            ):
                prio = item["priority"].lower()
                validated.append(
                    {
                        "category": item["category"].strip()[:60],
                        "priority": prio if prio in {"high", "medium", "low"} else "medium",
                        "title": item["title"].strip()[:200],
                        "description": item["description"].strip(),
                        "action_item": item["action_item"].strip(),
                    }
                )
        return validated
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return []


def generate_feedback(
    section_result: SectionDetectionResult,
    skills_result: SkillExtractionResult,
    analyzed_jd: AnalyzedJobDescription,
    match_result: MatchResult,
    quality_metrics: dict,
    enable_llm: bool = False,
    openai_api_key: str = "",
) -> FeedbackResult:
    """
    Generate honest, explainable, NLP-driven feedback and actionable improvement
    recommendations grounded strictly in detected findings. Never advises
    fabricating qualifications or experience, and never claims an LLM was called
    unless an actual external API call succeeded.
    """
    strengths: list[str] = []
    weaknesses: list[str] = []
    recommendations: list[dict] = []
    checklist: list[dict] = []

    sections = section_result.sections_status

    if section_result.completeness_pct >= 75:
        strengths.append(
            f"Strong structural completeness ({section_result.completeness_pct}% across standard resume sections)."
        )
    if len(skills_result.technical_skills) >= 6:
        strengths.append(
            f"Broad technical skill coverage ({len(skills_result.technical_skills)} recognized technical skills identified)."
        )
    demonstrated_count = match_result.experience_indicators.get("demonstrated_skills_count", 0)
    if demonstrated_count >= 3:
        strengths.append(
            f"{demonstrated_count} skills are directly evidenced within your Work Experience or Projects sections."
        )
    if quality_metrics.get("quantified_achievements_count", 0) >= 3:
        strengths.append(
            f"Good use of measurable outcomes ({quality_metrics['quantified_achievements_count']} quantified achievements detected)."
        )
    if quality_metrics.get("action_verbs_count", 0) >= 6:
        strengths.append(
            f"Effective active language with {quality_metrics['action_verbs_count']} distinct strong action verbs."
        )
    if analyzed_jd.has_job_description and (match_result.skills_match_pct or 0) >= 70:
        strengths.append(
            f"Strong alignment with target role skills ({match_result.skills_match_pct}% weighted skills match)."
        )

    if not sections["contact_information"]["detected"]:
        weaknesses.append("Contact information could not be reliably detected.")
        recommendations.append(
            {
                "category": "Structure",
                "priority": "high",
                "title": "Add Clear Contact Details at the Top",
                "description": "Recruiters and ATS parsers expect a reachable email, phone number, and professional profile link (e.g., LinkedIn or GitHub).",
                "action_item": "Include a clean header with your professional email, phone number, city/region, and portfolio or GitHub URL.",
            }
        )
        checklist.append({"task": "Verify header includes email, phone, and LinkedIn/GitHub links", "priority": "high"})

    if not sections["professional_summary"]["detected"]:
        weaknesses.append("Missing a dedicated Professional Summary or Career Objective section.")
        recommendations.append(
            {
                "category": "Summary",
                "priority": "medium",
                "title": "Add a Focused 2–3 Sentence Professional Summary",
                "description": "A concise summary helps reviewers quickly understand your specialization, core technologies, and target direction.",
                "action_item": "Write a 2–3 sentence summary highlighting your actual background, core stack, and the value you bring to the target role.",
            }
        )
        checklist.append({"task": "Write a concise 2–3 sentence tailored Professional Summary", "priority": "medium"})

    if not sections["work_experience"]["detected"]:
        weaknesses.append("No dedicated Work Experience or Internships section detected.")
        recommendations.append(
            {
                "category": "Experience",
                "priority": "high",
                "title": "Highlight Practical Experience or Internships Clearly",
                "description": "Hiring teams look for applied experience under a clear Work Experience or Internships heading.",
                "action_item": "If you have internships, freelance work, or assistantships, group them under a clear 'Work Experience' heading with bulleted accomplishments.",
            }
        )
        checklist.append({"task": "Organize internships or roles under a clear Work Experience heading", "priority": "high"})

    if not sections["projects"]["detected"]:
        weaknesses.append("No dedicated Projects section was found.")
        recommendations.append(
            {
                "category": "Projects",
                "priority": "medium",
                "title": "Include a Projects Section Demonstrating Applied Skills",
                "description": "Projects provide concrete evidence of how you apply listed skills in practice.",
                "action_item": "Document 2–3 genuine academic, personal, or open-source projects noting your architecture choices, tools used, and outcomes.",
            }
        )
        checklist.append({"task": "Add 2–3 real projects with tools used and measurable results", "priority": "medium"})

    if not sections["education"]["detected"]:
        weaknesses.append("Education details appear incomplete or lack a clear section heading.")
        recommendations.append(
            {
                "category": "Education",
                "priority": "medium",
                "title": "Clarify Education Credentials",
                "description": "Include degree title, institution name, and graduation year (or expected completion).",
                "action_item": "Add an Education section listing your degree, major, institution, and relevant coursework if applicable.",
            }
        )
        checklist.append({"task": "Verify Education includes degree, institution, and dates", "priority": "medium"})

    if not sections["technical_skills"]["detected"]:
        weaknesses.append("Missing an organized Technical Skills section.")
        recommendations.append(
            {
                "category": "Skills",
                "priority": "high",
                "title": "Create a Categorized Technical Skills Section",
                "description": "Grouping skills by category (Languages, Frameworks, Databases, Tools) improves readability for both humans and parsers.",
                "action_item": "Add a 'Technical Skills' section grouped logically, listing only tools and technologies you can genuinely discuss.",
            }
        )
        checklist.append({"task": "Organize genuine technical skills into clear categories", "priority": "high"})

    if not sections["certifications"]["detected"] or not sections["achievements"]["detected"]:
        missing_supp = [
            sections[k]["label"]
            for k in ("certifications", "achievements")
            if not sections[k]["detected"]
        ]
        recommendations.append(
            {
                "category": "Credibility",
                "priority": "low",
                "title": f"Consider Adding {' & '.join(missing_supp)} if Applicable",
                "description": "Verified certifications, hackathon awards, or academic honors reinforce technical credibility when you hold them.",
                "action_item": f"If you hold completed {' or '.join(s.lower() for s in missing_supp)}, include them with issuing organization and year.",
            }
        )

    if quality_metrics.get("quantified_achievements_count", 0) < 2:
        weaknesses.append("Few quantified achievements (metrics, percentages, or scale indicators) found.")
        recommendations.append(
            {
                "category": "Impact",
                "priority": "high",
                "title": "Quantify Your Real-World Impact in Bullet Points",
                "description": "Statements backed by concrete numbers (e.g., latency reduced by 30%, 500+ active users, 95% test coverage) are far more compelling than generic task lists.",
                "action_item": "Review your Experience and Project bullets and add accurate, verifiable metrics such as performance gains, user counts, or time saved.",
            }
        )
        checklist.append({"task": "Add accurate numeric outcomes to at least 3 experience/project bullets", "priority": "high"})

    if quality_metrics.get("action_verbs_count", 0) < 5 or quality_metrics.get("weak_phrases_found"):
        weak_list = quality_metrics.get("weak_phrases_found", [])
        weak_note = (
            f" Avoid passive phrases like {', '.join(repr(p) for p in weak_list[:3])}."
            if weak_list
            else ""
        )
        weaknesses.append("Experience bullets could use stronger action-oriented phrasing.")
        recommendations.append(
            {
                "category": "Writing Quality",
                "priority": "medium",
                "title": "Strengthen Bullet Openings with Action Verbs",
                "description": f"Strong bullets start with decisive verbs (e.g., Designed, Engineered, Optimized, Automated) rather than duty descriptions.{weak_note}",
                "action_item": "Rewrite passive bullet points using a 'Action Verb + What You Built + Measurable Result' structure.",
            }
        )
        checklist.append({"task": "Replace passive phrasing with strong action verbs", "priority": "medium"})

    if quality_metrics.get("bullet_count", 0) < 4:
        weaknesses.append("Limited bullet-point formatting detected; dense paragraphs reduce scannability.")
        checklist.append({"task": "Format experience and project details as concise bullet points", "priority": "medium"})

    length_status = quality_metrics.get("length_assessment", "Optimal")
    if length_status == "Too Brief":
        weaknesses.append(f"Resume text is relatively brief ({quality_metrics.get('word_count', 0)} words) and may lack sufficient project/role detail.")
        recommendations.append(
            {
                "category": "Depth",
                "priority": "medium",
                "title": "Expand Technical Detail on Existing Work",
                "description": "Brief resumes often omit architecture context, testing practices, or specific contributions.",
                "action_item": "Elaborate on your actual responsibilities, tools applied, and challenges solved in your existing roles or projects.",
            }
        )
    elif length_status == "Dense / Long":
        weaknesses.append(f"Resume is quite lengthy ({quality_metrics.get('word_count', 0)} words); concise tailoring improves focus.")
        checklist.append({"task": "Trim outdated or redundant bullets to keep focus tight", "priority": "low"})

    if analyzed_jd.has_job_description:
        missing_req = [
            m["skill"] for m in match_result.missing_skills if m["requirement_type"] == "required"
        ]
        missing_pref = [
            m["skill"] for m in match_result.missing_skills if m["requirement_type"] == "preferred"
        ]
        listed_only_matched = [
            m["skill"]
            for m in match_result.matched_skills
            if not m["demonstrated_in_experience"]
        ]

        if missing_req:
            sample = ", ".join(missing_req[:6])
            weaknesses.append(
                f"Missing {len(missing_req)} required job skills in resume text: {sample}."
            )
            recommendations.append(
                {
                    "category": "Skill Gap",
                    "priority": "high",
                    "title": "Address Missing Required Job Skills Honestly",
                    "description": (
                        f"The job description emphasizes {sample}, which were not detected in your resume. "
                        "Never claim skills you do not possess; instead, surface genuine experience you may have omitted or plan targeted upskilling."
                    ),
                    "action_item": (
                        f"If you have real experience with any of ({sample}), describe where you used them. "
                        "For genuine skill gaps, build a focused learning project before applying."
                    ),
                }
            )
            checklist.append(
                {
                    "task": f"Review missing required skills ({sample}) — highlight real experience or plan upskilling",
                    "priority": "high",
                }
            )

        if missing_pref:
            sample_pref = ", ".join(missing_pref[:5])
            recommendations.append(
                {
                    "category": "Preferred Skills",
                    "priority": "low",
                    "title": "Check Optional/Preferred Role Skills",
                    "description": f"Preferred skills mentioned in the posting include {sample_pref}.",
                    "action_item": "If you have used any of these in coursework or side projects, mention them accurately in your projects or skills section.",
                }
            )

        if listed_only_matched:
            sample_listed = ", ".join(listed_only_matched[:5])
            weaknesses.append(
                f"Matched skills ({sample_listed}) appear only in a skills list without project or work context."
            )
            recommendations.append(
                {
                    "category": "Evidence",
                    "priority": "high",
                    "title": "Back Listed Skills with Concrete Experience or Project Evidence",
                    "description": (
                        f"Skills such as {sample_listed} were found only in your skills list. "
                        "Reviewers value seeing how you actually applied a technology rather than seeing it listed in isolation."
                    ),
                    "action_item": f"Add specific bullets in Work Experience or Projects showing how you applied {sample_listed} on real deliverables.",
                }
            )
            checklist.append(
                {
                    "task": f"Add real project/experience context for listed-only skills ({sample_listed})",
                    "priority": "high",
                }
            )

        if match_result.experience_indicators.get("role_title_alignment") is False and analyzed_jd.target_job_role:
            recommendations.append(
                {
                    "category": "Role Alignment",
                    "priority": "medium",
                    "title": f"Tailor Framing Toward '{analyzed_jd.target_job_role}'",
                    "description": "Your resume does not explicitly echo the target role terminology in its summary or experience framing.",
                    "action_item": f"Where truthful to your background, align your summary and project framing to highlight relevance for {analyzed_jd.target_job_role}.",
                }
            )

    feedback_mode = "nlp_rules"
    if enable_llm and openai_api_key:
        llm_recs = _fetch_optional_llm_recommendations(
            api_key=openai_api_key,
            target_role=analyzed_jd.target_job_role,
            section_result=section_result,
            match_result=match_result,
            quality_metrics=quality_metrics,
        )
        if llm_recs:
            recommendations.extend(llm_recs)
            feedback_mode = "nlp_rules_plus_llm"

    if not strengths:
        strengths.append("Document was successfully parsed and contains recognizable structured text.")
    if not weaknesses:
        weaknesses.append("No critical structural or keyword gaps were detected for the evaluated criteria.")
    if not checklist:
        checklist.append({"task": "Perform a final proofread for dates, links, and consistent formatting", "priority": "low"})

    return FeedbackResult(
        strengths=strengths,
        weaknesses=weaknesses,
        recommendations=recommendations,
        checklist=checklist,
        feedback_mode=feedback_mode,
    )
