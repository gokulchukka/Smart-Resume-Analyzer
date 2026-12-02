# Testing & Verification Report

## 1. Automated Backend Tests (`pytest`)
Command executed:
```bash
backend\venv\Scripts\pytest.exe backend\tests -v
```
Result: **15 passed** in 11.38s.

| Test Suite | Test Case | Status | Verified Coverage |
|---|---|---|---|
| `test_api_and_db.py` | `test_health_endpoint` | PASSED | `GET /api/health` status, SQLite check, `llm_enabled: false` |
| `test_api_and_db.py` | `test_full_api_workflow_pdf_and_docx_and_crud` | PASSED | PDF + JD (`201`), DOCX without JD (`job_match_pct: None`), list/stats, single get, PDF report stream (`%PDF-`), delete (`200` + `404` after) |
| `test_api_and_db.py` | `test_invalid_uuid_and_missing_file_errors` | PASSED | `400` on malformed UUID and missing file |
| `test_api_and_db.py` | `test_custom_scoring_weights_via_api` | PASSED | Custom weight overrides (`201`), TF-IDF similarity, `feedback_mode`, and `400` on invalid weights |
| `test_nlp_scoring_feedback.py` | `test_section_detection_identifies_all_nine_sections` | PASSED | Detection of all 9 resume sections (`100.0%`) |
| `test_nlp_scoring_feedback.py` | `test_skill_synonym_mapping_and_proficiency_context` | PASSED | Synonym normalization (`js`, `postgres`, `k8s`, `tf`, `py`) & `demonstrated` vs `listed_only` evidence |
| `test_nlp_scoring_feedback.py` | `test_jd_matching_and_scoring_with_and_without_jd` | PASSED | Required vs preferred JD skills, weighted score formula, `None` job-match when no JD supplied |
| `test_nlp_scoring_feedback.py` | `test_feedback_never_advises_fabrication_and_detects_missing_items` | PASSED | Missing sections, missing JD skills, listed-only evidence feedback |
| `test_parsing_and_validation.py` | `test_pdf_validation_and_extraction` | PASSED | Path traversal filename sanitization & PyMuPDF text extraction |
| `test_parsing_and_validation.py` | `test_docx_validation_and_extraction` | PASSED | DOCX validation & python-docx extraction |
| `test_parsing_and_validation.py` | `test_reject_invalid_extension` | PASSED | Rejects `.exe` (`415`) |
| `test_parsing_and_validation.py` | `test_reject_spoofed_pdf_magic_bytes` | PASSED | Rejects non-PDF content with `.pdf` extension (`400`) |
| `test_parsing_and_validation.py` | `test_reject_corrupted_docx` | PASSED | Rejects malformed ZIP/DOCX (`400`) |
| `test_parsing_and_validation.py` | `test_reject_oversized_file` | PASSED | Rejects files exceeding upload limit (`413`) |
| `test_parsing_and_validation.py` | `test_empty_document_raises_parsing_error` | PASSED | Rejects empty/unreadable PDFs (`ResumeParsingError`) |

---

## 2. Frontend Production Build (`Vite`)
Command executed:
```bash
cd frontend && npm run build
```
Result: **Succeeded** (`vite v7.3.8`, 2094 modules transformed, `dist/index.html`, `dist/assets/index-DTzDF-y6.css`, `dist/assets/index-zrojDbzM.js` generated in 13.35s).

---

## 3. Live Frontend–Backend Integration Test
Executed against live Flask (`127.0.0.1:5000`) and Vite (`127.0.0.1:5173`) servers using the Vite `/api` proxy:

1. `GET http://127.0.0.1:5173/` → `200 OK`, served React app containing `ResumeIQ`.
2. `GET http://127.0.0.1:5173/api/health` → `200 OK`, `status: ok`, `database: connected`.
3. `POST http://127.0.0.1:5173/api/analyze` (PDF + Job Description) → `201 Created`, `overall=65.8`, `job_match=71.0%`, detected missing skill `Kubernetes`.
4. `POST http://127.0.0.1:5173/api/analyze` (DOCX without Job Description) → `201 Created`, `overall=58.0`, `has_job_description=False`, `job_match_pct=None`, `skills_match_pct=None`.
5. `GET http://127.0.0.1:5173/api/analyses` → `200 OK`, `total=2`, `avg=61.9`.
6. `GET http://127.0.0.1:5173/api/analyses/<id>/report` → `200 OK`, `6466 bytes` valid `%PDF-` stream.
7. `DELETE http://127.0.0.1:5173/api/analyses/<id>` → `200 OK`, cleaned up both test records from SQLite.
