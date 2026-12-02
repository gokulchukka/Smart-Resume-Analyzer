# REST API Documentation

Base URL (local development): `http://127.0.0.1:5000`

All endpoints return JSON (`Content-Type: application/json`) except PDF report downloads (`application/pdf`).

---

## 1. Health Check
`GET /api/health`

**Response (`200 OK`)**
```json
{
  "status": "ok",
  "service": "Smart Resume Analyzer API",
  "database": "connected",
  "max_upload_size_mb": 5,
  "llm_enabled": false,
  "timestamp": "2026-11-26T18:30:00+00:00"
}
```

---

## 2. Analyze Resume
`POST /api/analyze` (`multipart/form-data`)

**Form Fields**
- `file` (required): `.pdf` or `.docx` file (max `MAX_UPLOAD_SIZE_MB`, default `5` MB)
- `target_job_role` (optional): string (max 200 chars)
- `job_description` (optional): string (max 30,000 chars)

**Response (`201 Created`)**
```json
{
  "analysis": {
    "id": "uuid-string",
    "filename": "resume.pdf",
    "file_type": "pdf",
    "file_size_bytes": 42190,
    "target_job_role": "Full-Stack Software Engineer",
    "has_job_description": true,
    "created_at": "2026-11-26T18:30:00+00:00",
    "overall_score": 82.4,
    "section_completeness_pct": 100.0,
    "job_match_pct": 76.5,
    "skills_match_pct": 80.0,
    "score_breakdown": {
      "mode": "job_comparison",
      "configured_weights": {
        "section_completeness": 25.0,
        "keyword_alignment": 35.0,
        "skills_alignment": 25.0,
        "content_quality": 15.0
      },
      "components": [],
      "explanation": "..."
    },
    "detected_sections": {},
    "extracted_skills": {},
    "matched_keywords": [],
    "missing_keywords": [],
    "strengths": [],
    "weaknesses": [],
    "checklist": [],
    "quality_metrics": {},
    "experience_indicators": {},
    "recommendations": []
  }
}
```

**Error Responses**
- `400 Bad Request`: Missing file, empty file, invalid UUID, or invalid file content signature
- `413 Payload Too Large`: Exceeds maximum upload size
- `415 Unsupported Media Type`: Extension other than `.pdf` or `.docx`
- `422 Unprocessable Entity`: Corrupted, encrypted, or unreadable/image-only document

---

## 3. List Analyses & Dashboard Stats
`GET /api/analyses`

**Response (`200 OK`)**
```json
{
  "analyses": [],
  "stats": {
    "total_analyses": 0,
    "average_score": 0.0,
    "best_score": 0.0,
    "top_skills": []
  }
}
```

---

## 4. Get Single Analysis
`GET /api/analyses/<id>`

- `200 OK`: Full analysis object
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Analysis record does not exist

---

## 5. Delete Analysis
`DELETE /api/analyses/<id>`

- `200 OK`: `{"message": "Analysis deleted successfully.", "id": "..."}`
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Analysis record does not exist

---

## 6. Download PDF Report
`GET /api/analyses/<id>/report`

- `200 OK`: Binary PDF stream (`Content-Type: application/pdf`, `Content-Disposition: attachment`)
- `400 Bad Request` / `404 Not Found` on invalid or missing ID
