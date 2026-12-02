from dataclasses import dataclass


@dataclass
class ScoreResult:
    overall_score: float
    section_completeness_pct: float
    job_match_pct: float | None
    skills_match_pct: float | None
    score_breakdown: dict


def calculate_scores(
    section_completeness_pct: float,
    keyword_coverage_pct: float | None,
    skills_match_pct: float | None,
    content_quality_score: float,
    has_job_description: bool,
    weights: dict[str, float] | None = None,
) -> ScoreResult:
    """
    Transparent weighted scoring engine.
    Default weights:
      - Section Completeness: 25%
      - Job Keyword Alignment: 35%
      - Skills Alignment: 25%
      - Content Quality Indicators: 15%

    When no Job Description is provided, job_match_pct and skills_match_pct are
    intentionally omitted (None), and the overall resume readiness score is
    computed solely from Section Completeness and Content Quality using their
    renormalized weights.
    """
    w = weights or {
        "section_completeness": 25.0,
        "keyword_alignment": 35.0,
        "skills_alignment": 25.0,
        "content_quality": 15.0,
    }

    w_sec = float(w.get("section_completeness", 25.0))
    w_kw = float(w.get("keyword_alignment", 35.0))
    w_sk = float(w.get("skills_alignment", 25.0))
    w_qual = float(w.get("content_quality", 15.0))

    if has_job_description and keyword_coverage_pct is not None and skills_match_pct is not None:
        total_weight = w_sec + w_kw + w_sk + w_qual
        if total_weight <= 0:
            total_weight = 100.0

        eff_sec = (w_sec / total_weight) * 100.0
        eff_kw = (w_kw / total_weight) * 100.0
        eff_sk = (w_sk / total_weight) * 100.0
        eff_qual = (w_qual / total_weight) * 100.0

        overall = (
            section_completeness_pct * (w_sec / total_weight)
            + keyword_coverage_pct * (w_kw / total_weight)
            + skills_match_pct * (w_sk / total_weight)
            + content_quality_score * (w_qual / total_weight)
        )

        # Job Match % reflects combined keyword & skills alignment for the target role
        jd_weight_sum = w_kw + w_sk
        job_match_pct = (
            (keyword_coverage_pct * w_kw + skills_match_pct * w_sk) / jd_weight_sum
            if jd_weight_sum > 0
            else (keyword_coverage_pct + skills_match_pct) / 2.0
        )

        explanation = (
            f"Overall Compatibility Score ({round(overall, 1)}/100) = "
            f"({round(section_completeness_pct, 1)} × {round(eff_sec, 1)}% Section Completeness) + "
            f"({round(keyword_coverage_pct, 1)} × {round(eff_kw, 1)}% Job Keyword Alignment) + "
            f"({round(skills_match_pct, 1)} × {round(eff_sk, 1)}% Skills Alignment) + "
            f"({round(content_quality_score, 1)} × {round(eff_qual, 1)}% Content Quality)."
        )

        breakdown = {
            "mode": "job_comparison",
            "configured_weights": {
                "section_completeness": round(eff_sec, 1),
                "keyword_alignment": round(eff_kw, 1),
                "skills_alignment": round(eff_sk, 1),
                "content_quality": round(eff_qual, 1),
            },
            "components": [
                {
                    "key": "section_completeness",
                    "label": "Section Completeness",
                    "score": round(section_completeness_pct, 1),
                    "weight": round(eff_sec, 1),
                    "weighted_contribution": round(
                        section_completeness_pct * (eff_sec / 100.0), 1
                    ),
                    "rationale": "Evaluates presence of 9 standard resume sections.",
                },
                {
                    "key": "keyword_alignment",
                    "label": "Job Keyword Alignment",
                    "score": round(keyword_coverage_pct, 1),
                    "weight": round(eff_kw, 1),
                    "weighted_contribution": round(
                        keyword_coverage_pct * (eff_kw / 100.0), 1
                    ),
                    "rationale": "Percentage of salient job description terms covered in the resume.",
                },
                {
                    "key": "skills_alignment",
                    "label": "Skills Alignment",
                    "score": round(skills_match_pct, 1),
                    "weight": round(eff_sk, 1),
                    "weighted_contribution": round(
                        skills_match_pct * (eff_sk / 100.0), 1
                    ),
                    "rationale": (
                        "Weighted match of required/preferred job skills, awarding 100% credit "
                        "when demonstrated in Experience/Projects and 75% when listed only."
                    ),
                },
                {
                    "key": "content_quality",
                    "label": "Content Quality Indicators",
                    "score": round(content_quality_score, 1),
                    "weight": round(eff_qual, 1),
                    "weighted_contribution": round(
                        content_quality_score * (eff_qual / 100.0), 1
                    ),
                    "rationale": "Measures action verbs, quantified achievements, bullet structure, and length.",
                },
            ],
            "explanation": explanation,
        }

        return ScoreResult(
            overall_score=round(max(0.0, min(100.0, overall)), 1),
            section_completeness_pct=round(section_completeness_pct, 1),
            job_match_pct=round(max(0.0, min(100.0, job_match_pct)), 1),
            skills_match_pct=round(max(0.0, min(100.0, skills_match_pct)), 1),
            score_breakdown=breakdown,
        )

    # No Job Description supplied: do NOT calculate a job-match score
    intrinsic_sum = w_sec + w_qual
    if intrinsic_sum <= 0:
        intrinsic_sum = 40.0
    eff_sec = (w_sec / intrinsic_sum) * 100.0
    eff_qual = (w_qual / intrinsic_sum) * 100.0

    overall = (
        section_completeness_pct * (w_sec / intrinsic_sum)
        + content_quality_score * (w_qual / intrinsic_sum)
    )

    explanation = (
        f"No Job Description was supplied, so Job Keyword Alignment and Skills Alignment "
        f"were not calculated. Resume Readiness Score ({round(overall, 1)}/100) = "
        f"({round(section_completeness_pct, 1)} × {round(eff_sec, 1)}% Section Completeness) + "
        f"({round(content_quality_score, 1)} × {round(eff_qual, 1)}% Content Quality)."
    )

    breakdown = {
        "mode": "resume_only",
        "configured_weights": {
            "section_completeness": round(eff_sec, 1),
            "keyword_alignment": 0.0,
            "skills_alignment": 0.0,
            "content_quality": round(eff_qual, 1),
        },
        "components": [
            {
                "key": "section_completeness",
                "label": "Section Completeness",
                "score": round(section_completeness_pct, 1),
                "weight": round(eff_sec, 1),
                "weighted_contribution": round(
                    section_completeness_pct * (eff_sec / 100.0), 1
                ),
                "rationale": "Evaluates presence of 9 standard resume sections.",
            },
            {
                "key": "keyword_alignment",
                "label": "Job Keyword Alignment",
                "score": None,
                "weight": 0.0,
                "weighted_contribution": None,
                "rationale": "Not calculated because no job description was provided.",
            },
            {
                "key": "skills_alignment",
                "label": "Skills Alignment",
                "score": None,
                "weight": 0.0,
                "weighted_contribution": None,
                "rationale": "Not calculated because no job description was provided.",
            },
            {
                "key": "content_quality",
                "label": "Content Quality Indicators",
                "score": round(content_quality_score, 1),
                "weight": round(eff_qual, 1),
                "weighted_contribution": round(
                    content_quality_score * (eff_qual / 100.0), 1
                ),
                "rationale": "Measures action verbs, quantified achievements, bullet structure, and length.",
            },
        ],
        "explanation": explanation,
    }

    return ScoreResult(
        overall_score=round(max(0.0, min(100.0, overall)), 1),
        section_completeness_pct=round(section_completeness_pct, 1),
        job_match_pct=None,
        skills_match_pct=None,
        score_breakdown=breakdown,
    )
