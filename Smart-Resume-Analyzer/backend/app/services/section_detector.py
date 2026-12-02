import re
from dataclasses import dataclass

SECTION_DEFINITIONS = [
    ("contact_information", "Contact Information"),
    ("professional_summary", "Professional Summary"),
    ("education", "Education"),
    ("technical_skills", "Technical Skills"),
    ("soft_skills", "Soft Skills"),
    ("work_experience", "Work Experience"),
    ("projects", "Projects"),
    ("certifications", "Certifications"),
    ("achievements", "Achievements"),
]

_HEADER_PATTERNS: dict[str, list[str]] = {
    "contact_information": [
        r"contact",
        r"contact\s+info(?:rmation)?",
        r"personal\s+details",
        r"personal\s+info(?:rmation)?",
    ],
    "professional_summary": [
        r"(?:professional\s+)?summary",
        r"career\s+summary",
        r"executive\s+summary",
        r"(?:career\s+)?objective",
        r"summary\s*(?:&|and)\s*objective",
        r"profile",
        r"about\s+me",
    ],
    "education": [
        r"education",
        r"academic\s+background",
        r"educational\s+qualifications?",
        r"education\s*(?:&|and)\s*(?:training|certifications?)",
        r"academics",
    ],
    "technical_skills": [
        r"(?:technical\s+)?skills",
        r"skills\s*(?:&|and)\s*(?:tools|technologies|competencies)",
        r"core\s+competencies",
        r"tech(?:nical)?\s+stack",
        r"technologies",
        r"tools\s*(?:&|and)\s*technologies",
        r"areas\s+of\s+expertise",
    ],
    "soft_skills": [
        r"soft\s+skills",
        r"interpersonal\s+skills",
        r"professional\s+skills",
        r"personal\s+strengths",
        r"core\s+strengths",
    ],
    "work_experience": [
        r"(?:work|professional|relevant|employment)\s+experience",
        r"experience",
        r"employment\s+history",
        r"work\s+history",
        r"career\s+history",
        r"internships?",
    ],
    "projects": [
        r"(?:key|personal|academic|selected|technical)?\s*projects?",
        r"project\s+experience",
    ],
    "certifications": [
        r"certifications?",
        r"licenses?\s*(?:&|and)?\s*certifications?",
        r"credentials",
        r"courses?\s*(?:&|and)?\s*certifications?",
        r"professional\s+development",
    ],
    "achievements": [
        r"achievements?",
        r"awards?\s*(?:&|and)?\s*(?:honors?|achievements?)",
        r"honors?\s*(?:&|and)?\s*awards?",
        r"accomplishments?",
        r"extracurricular\s+achievements?",
    ],
}

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(
    r"(?:\+?\d{1,3}[\s.-])?(?:\(?\d{3}\)?[\s.-])\d{3}[\s.-]\d{4}"
)
_PROFILE_LINK_RE = re.compile(r"(?:linkedin\.com|github\.com|gitlab\.com|portfolio)", re.I)
_EDUCATION_SIGNAL_RE = re.compile(
    r"\b(?:b\.?tech|b\.?e\.?|b\.?s\.?c?|m\.?tech|m\.?s\.?c?|m\.?b\.?a|ph\.?d|"
    r"bachelor|master|university|college|institute of technology|gpa|cgpa)\b",
    re.I,
)


@dataclass
class SectionDetectionResult:
    sections_status: dict[str, dict]
    detected_keys: list[str]
    missing_keys: list[str]
    completeness_pct: float
    section_texts: dict[str, str]


def _match_header_line(line: str) -> str | None:
    """Return canonical section key if the line looks like a standalone section header."""
    cleaned = re.sub(r"^[\s\-•*#|_:=]+|[\s\-•*#|_:=]+$", "", line).strip()
    if not cleaned or len(cleaned) > 55 or len(cleaned.split()) > 6:
        return None
    # Avoid treating bullet points or sentences ending with period as headers
    if line.startswith("- ") or cleaned.endswith("."):
        return None

    lowered = cleaned.lower()
    for section_key, patterns in _HEADER_PATTERNS.items():
        for pat in patterns:
            if re.fullmatch(pat, lowered):
                return section_key
    return None


def detect_sections(normalized_text: str, lines: list[str], extracted_soft_skills: list[str] | None = None) -> SectionDetectionResult:
    """
    Detect standard resume sections and segment text by section for context-aware matching.
    Does not retain raw contact PII in the returned structure.
    """
    buckets: dict[str, list[str]] = {key: [] for key, _ in SECTION_DEFINITIONS}
    buckets["preamble"] = []

    explicit_headers_found: set[str] = set()
    current_section = "preamble"

    for line in lines:
        matched_section = _match_header_line(line)
        if matched_section:
            current_section = matched_section
            explicit_headers_found.add(matched_section)
            continue
        buckets[current_section].append(line)

    # Check contact signals in preamble or contact section (without saving PII values)
    contact_area = "\n".join(buckets["preamble"][:8] + buckets["contact_information"])
    has_email = bool(_EMAIL_RE.search(contact_area))
    has_phone = bool(_PHONE_RE.search(contact_area))
    has_links = bool(_PROFILE_LINK_RE.search(contact_area))
    contact_detected = (
        "contact_information" in explicit_headers_found
        or has_email
        or has_phone
        or has_links
    )

    # Fallback content checks for education and soft skills
    education_detected = (
        "education" in explicit_headers_found
        and len(buckets["education"]) > 0
    ) or bool(_EDUCATION_SIGNAL_RE.search(normalized_text))

    soft_skills_detected = (
        "soft_skills" in explicit_headers_found
        and len(buckets["soft_skills"]) > 0
    ) or bool(extracted_soft_skills and len(extracted_soft_skills) >= 2)

    sections_status: dict[str, dict] = {}
    detected_keys: list[str] = []
    missing_keys: list[str] = []

    for key, label in SECTION_DEFINITIONS:
        if key == "contact_information":
            found = contact_detected
            signals = []
            if has_email:
                signals.append("email")
            if has_phone:
                signals.append("phone")
            if has_links:
                signals.append("profile link")
            detail = (
                f"Detected ({', '.join(signals)})"
                if signals
                else ("Header detected" if found else "Not detected")
            )
        elif key == "education":
            found = education_detected
            detail = (
                "Dedicated section found"
                if "education" in explicit_headers_found
                else ("Academic credentials detected" if found else "Not detected")
            )
        elif key == "soft_skills":
            found = soft_skills_detected
            detail = (
                "Dedicated section found"
                if "soft_skills" in explicit_headers_found
                else (
                    f"{len(extracted_soft_skills)} soft skills identified"
                    if found and extracted_soft_skills
                    else "Not detected"
                )
            )
        else:
            found = key in explicit_headers_found and len(buckets[key]) > 0
            # Edge case: header exists right before next section or inline content
            if key in explicit_headers_found and not found:
                found = True
            detail = (
                f"Found ({len(buckets[key])} lines)"
                if found
                else "Section missing"
            )

        sections_status[key] = {
            "key": key,
            "label": label,
            "detected": found,
            "detail": detail,
        }
        if found:
            detected_keys.append(key)
        else:
            missing_keys.append(key)

    total_sections = len(SECTION_DEFINITIONS)
    completeness_pct = round((len(detected_keys) / total_sections) * 100.0, 1)

    section_texts = {
        key: "\n".join(line_list) for key, line_list in buckets.items()
    }

    return SectionDetectionResult(
        sections_status=sections_status,
        detected_keys=detected_keys,
        missing_keys=missing_keys,
        completeness_pct=completeness_pct,
        section_texts=section_texts,
    )
