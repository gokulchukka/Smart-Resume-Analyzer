from io import BytesIO
from tests.conftest import (
    SAMPLE_JOB_DESCRIPTION,
    SAMPLE_RESUME_TEXT,
    build_docx_bytes,
    build_pdf_bytes,
)


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert data["llm_enabled"] is False


def test_full_api_workflow_pdf_and_docx_and_crud(client):
    # 1. Analyze a PDF resume with JD
    pdf_bytes = build_pdf_bytes(SAMPLE_RESUME_TEXT)
    res_pdf = client.post(
        "/api/analyze",
        data={
            "file": (BytesIO(pdf_bytes), "alex_resume.pdf"),
            "target_job_role": "Full-Stack Software Engineer",
            "job_description": SAMPLE_JOB_DESCRIPTION,
        },
        content_type="multipart/form-data",
    )
    assert res_pdf.status_code == 201
    analysis_pdf = res_pdf.get_json()["analysis"]
    pdf_id = analysis_pdf["id"]
    assert analysis_pdf["filename"] == "alex_resume.pdf"
    assert analysis_pdf["has_job_description"] is True
    assert analysis_pdf["overall_score"] > 50
    assert analysis_pdf["job_match_pct"] is not None
    assert len(analysis_pdf["recommendations"]) > 0

    # 2. Analyze a DOCX resume WITHOUT JD
    docx_bytes = build_docx_bytes(SAMPLE_RESUME_TEXT)
    res_docx = client.post(
        "/api/analyze",
        data={
            "file": (BytesIO(docx_bytes), "alex_resume.docx"),
            "target_job_role": "Backend Engineer",
            "job_description": "",
        },
        content_type="multipart/form-data",
    )
    assert res_docx.status_code == 201
    analysis_docx = res_docx.get_json()["analysis"]
    assert analysis_docx["has_job_description"] is False
    assert analysis_docx["job_match_pct"] is None
    assert analysis_docx["skills_match_pct"] is None

    # 3. List analyses & dashboard stats
    res_list = client.get("/api/analyses")
    assert res_list.status_code == 200
    list_data = res_list.get_json()
    assert list_data["stats"]["total_analyses"] == 2
    assert len(list_data["analyses"]) == 2
    assert len(list_data["stats"]["top_skills"]) > 0

    # 4. Get single analysis
    res_get = client.get(f"/api/analyses/{pdf_id}")
    assert res_get.status_code == 200
    assert res_get.get_json()["analysis"]["id"] == pdf_id

    # 5. Download PDF report and verify rendered text has no raw XML tags
    res_report = client.get(f"/api/analyses/{pdf_id}/report")
    assert res_report.status_code == 200
    assert res_report.mimetype == "application/pdf"
    assert res_report.data.startswith(b"%PDF-")

    import fitz

    report_doc = fitz.open(stream=res_report.data, filetype="pdf")
    report_text = "\n".join(page.get_text("text") for page in report_doc)
    report_doc.close()
    assert "<b>" not in report_text
    assert "<font" not in report_text
    assert "Component" in report_text
    assert "alex_resume.pdf" in report_text

    # 6. Delete analysis and confirm removal
    res_del = client.delete(f"/api/analyses/{pdf_id}")
    assert res_del.status_code == 200
    res_after = client.get(f"/api/analyses/{pdf_id}")
    assert res_after.status_code == 404


def test_invalid_uuid_and_missing_file_errors(client):
    assert client.get("/api/analyses/not-a-uuid").status_code == 400
    assert client.delete("/api/analyses/not-a-uuid").status_code == 400
    assert client.post("/api/analyze", data={}).status_code == 400


def test_custom_scoring_weights_via_api(client):
    pdf_bytes = build_pdf_bytes(SAMPLE_RESUME_TEXT)
    res = client.post(
        "/api/analyze",
        data={
            "file": (BytesIO(pdf_bytes), "weighted_resume.pdf"),
            "target_job_role": "Full-Stack Software Engineer",
            "job_description": SAMPLE_JOB_DESCRIPTION,
            "weight_section_completeness": "40",
            "weight_keyword_alignment": "20",
            "weight_skills_alignment": "20",
            "weight_content_quality": "20",
        },
        content_type="multipart/form-data",
    )
    assert res.status_code == 201
    analysis = res.get_json()["analysis"]
    assert analysis["score_breakdown"]["configured_weights"]["section_completeness"] == 40.0
    assert analysis["experience_indicators"]["feedback_mode"] == "nlp_rules"
    assert analysis["experience_indicators"]["semantic_similarity_pct"] > 0

    bad = client.post(
        "/api/analyze",
        data={
            "file": (BytesIO(pdf_bytes), "weighted_resume.pdf"),
            "weight_section_completeness": "-5",
        },
        content_type="multipart/form-data",
    )
    assert bad.status_code == 400
