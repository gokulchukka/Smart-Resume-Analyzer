from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#2563EB")
SLATE_LIGHT = colors.HexColor("#F8FAFC")
SLATE_BORDER = colors.HexColor("#CBD5E1")
TEXT_DARK = colors.HexColor("#1E293B")
TEXT_MUTED = colors.HexColor("#475569")


def _escape_xml(text: str) -> str:
    return (
        str(text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _safe_p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(_escape_xml(text), style)


def _markup_p(markup_text: str, style: ParagraphStyle) -> Paragraph:
    """Create a Paragraph with trusted ReportLab XML markup."""
    return Paragraph(markup_text, style)


def generate_analysis_pdf(analysis_dict: dict) -> BytesIO:
    """
    Generate a clean, professional PDF report from a serialized ResumeAnalysis dict.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title=f"Resume Analysis Report - {analysis_dict.get('filename', 'Resume')}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=19,
        leading=24,
        textColor=colors.white,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#E0F2FE"),
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_DARK,
        spaceAfter=4,
    )
    muted_style = ParagraphStyle(
        "MutedText",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=TEXT_MUTED,
    )

    story = []

    # Header Banner
    target_role = _escape_xml(
        analysis_dict.get("target_job_role") or "General Evaluation"
    )
    analyzed_ts = _escape_xml(
        str(analysis_dict.get("created_at", ""))[:19].replace("T", " ")
    )
    banner_table = Table(
        [
            [_safe_p("Smart Resume Analyzer — AI Feedback Report", title_style)],
            [
                _markup_p(
                    f"Target Role: <b>{target_role}</b>  |  Analyzed: {analyzed_ts} UTC",
                    subtitle_style,
                )
            ],
        ],
        colWidths=[7.2 * inch],
    )
    banner_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("LEFTPADDING", (0, 0), (-1, -1), 16),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("TOPPADDING", (0, 0), (0, 0), 14),
                ("BOTTOMPADDING", (0, 1), (0, 1), 14),
            ]
        )
    )
    story.append(banner_table)
    story.append(Spacer(1, 12))

    # Overview Summary Table
    overall = analysis_dict.get("overall_score", 0)
    completeness = analysis_dict.get("section_completeness_pct", 0)
    job_match = analysis_dict.get("job_match_pct")
    skills_match = analysis_dict.get("skills_match_pct")
    filename_safe = _escape_xml(analysis_dict.get("filename", ""))
    analysis_id_safe = _escape_xml(str(analysis_dict.get("id", ""))[:18] + "...")

    meta_rows = [
        [
            _markup_p("<b>Resume File</b>", body_style),
            _safe_p(filename_safe, body_style),
            _markup_p("<b>Overall Score</b>", body_style),
            _markup_p(f"<b>{_escape_xml(overall)} / 100</b>", body_style),
        ],
        [
            _markup_p("<b>Section Completeness</b>", body_style),
            _safe_p(f"{completeness}%", body_style),
            _markup_p("<b>Job Match %</b>", body_style),
            _safe_p(
                f"{job_match}%" if job_match is not None else "N/A (No JD)",
                body_style,
            ),
        ],
        [
            _markup_p("<b>Skills Match %</b>", body_style),
            _safe_p(
                f"{skills_match}%" if skills_match is not None else "N/A (No JD)",
                body_style,
            ),
            _markup_p("<b>Analysis ID</b>", body_style),
            _safe_p(analysis_id_safe, muted_style),
        ],
    ]
    meta_table = Table(
        meta_rows, colWidths=[1.55 * inch, 2.05 * inch, 1.55 * inch, 2.05 * inch]
    )
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_LIGHT),
                ("BOX", (0, 0), (-1, -1), 0.75, SLATE_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, SLATE_BORDER),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(meta_table)

    # Score Breakdown
    story.append(_safe_p("Score Breakdown & Calculation", section_heading))
    breakdown = analysis_dict.get("score_breakdown", {})
    if breakdown.get("explanation"):
        story.append(_safe_p(breakdown["explanation"], muted_style))
        story.append(Spacer(1, 6))

    comp_rows = [
        [
            _markup_p(f"<font color='#FFFFFF'><b>{h}</b></font>", body_style)
            for h in ("Component", "Score", "Weight", "Contribution")
        ]
    ]
    for comp in breakdown.get("components", []):
        comp_rows.append(
            [
                _safe_p(comp.get("label", ""), body_style),
                _safe_p(
                    f"{comp['score']}%" if comp.get("score") is not None else "N/A",
                    body_style,
                ),
                _safe_p(f"{comp.get('weight', 0)}%", body_style),
                _safe_p(
                    f"{comp['weighted_contribution']}"
                    if comp.get("weighted_contribution") is not None
                    else "N/A",
                    body_style,
                ),
            ]
        )

    comp_table = Table(
        comp_rows, colWidths=[3.0 * inch, 1.4 * inch, 1.4 * inch, 1.4 * inch]
    )
    comp_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("BOX", (0, 0), (-1, -1), 0.75, SLATE_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, SLATE_BORDER),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(comp_table)

    # Detected Sections
    story.append(_safe_p("Detected Resume Sections", section_heading))
    detected_sections = analysis_dict.get("detected_sections", {})
    sec_rows = [
        [
            _markup_p("<font color='#FFFFFF'><b>Section</b></font>", body_style),
            _markup_p("<font color='#FFFFFF'><b>Status</b></font>", body_style),
            _markup_p("<font color='#FFFFFF'><b>Details</b></font>", body_style),
        ]
    ]
    for sec in detected_sections.values():
        status_txt = (
            "<font color='#059669'><b>Detected</b></font>"
            if sec.get("detected")
            else "<font color='#DC2626'><b>Missing</b></font>"
        )
        sec_rows.append(
            [
                _safe_p(sec.get("label", ""), body_style),
                _markup_p(status_txt, body_style),
                _safe_p(sec.get("detail", ""), muted_style),
            ]
        )
    sec_table = Table(sec_rows, colWidths=[2.3 * inch, 1.2 * inch, 3.7 * inch])
    sec_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("BOX", (0, 0), (-1, -1), 0.75, SLATE_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, SLATE_BORDER),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(sec_table)

    # Keywords & Skills Summary
    story.append(_safe_p("Skills & Keyword Alignment", section_heading))
    all_sk = (analysis_dict.get("extracted_skills") or {}).get("all_skills", [])
    story.append(
        _markup_p(
            f"<b>Extracted Resume Skills ({len(all_sk)}):</b> "
            + (_escape_xml(", ".join(all_sk)) if all_sk else "None detected"),
            body_style,
        )
    )

    matched_kw = analysis_dict.get("matched_keywords", [])
    missing_kw = analysis_dict.get("missing_keywords", [])
    if analysis_dict.get("has_job_description"):
        story.append(
            _markup_p(
                f"<b>Matched Keywords ({len(matched_kw)}):</b> "
                + (_escape_xml(", ".join(matched_kw)) if matched_kw else "None detected"),
                body_style,
            )
        )
        story.append(
            _markup_p(
                f"<b>Missing Keywords ({len(missing_kw)}):</b> "
                + (
                    _escape_xml(", ".join(missing_kw))
                    if missing_kw
                    else "None — all tracked terms covered"
                ),
                body_style,
            )
        )

    # Strengths & Weaknesses
    story.append(_safe_p("Strengths & Improvement Areas", section_heading))
    for item in analysis_dict.get("strengths", []):
        story.append(_safe_p(f"• [Strength] {item}", body_style))
    for item in analysis_dict.get("weaknesses", []):
        story.append(_safe_p(f"• [Gap] {item}", body_style))

    # Personalized Recommendations
    story.append(_safe_p("Personalized Recommendations", section_heading))
    for idx, rec in enumerate(analysis_dict.get("recommendations", []), start=1):
        prio = _escape_xml(str(rec.get("priority", "medium")).upper())
        title_safe = _escape_xml(rec.get("title", ""))
        desc_safe = _escape_xml(rec.get("description", ""))
        action_safe = _escape_xml(rec.get("action_item", ""))
        story.append(
            _markup_p(
                f"<b>{idx}. [{prio}] {title_safe}</b> — {desc_safe}",
                body_style,
            )
        )
        story.append(
            _markup_p(f"<i>Action:</i> {action_safe}", muted_style)
        )
        story.append(Spacer(1, 3))

    # Improvement Checklist
    checklist = analysis_dict.get("checklist", [])
    if checklist:
        story.append(_safe_p("Improvement Checklist", section_heading))
        for item in checklist:
            story.append(_safe_p(f"[ ] {item.get('task', '')}", body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer
