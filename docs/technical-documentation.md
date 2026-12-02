# ResumeIQ Technical Documentation

**Project:** Smart Resume Analyzer (ResumeIQ)  
**Purpose:** Explain the implemented application, its analysis pipeline, scoring, data storage, and API.  
**Source of truth:** Current files under `frontend/src` and `backend/app`.  
**Reviewed:** 28 November 2026

## 1. Product overview

ResumeIQ is a local full-stack web application for reviewing text-based PDF and DOCX resumes. A user may optionally provide a target role and job description. The service extracts document text, detects common resume sections, identifies catalogued skills, compares them with job requirements, computes transparent scores, and presents evidence-based recommendations. Analyses are persisted in SQLite and can be revisited, deleted, or downloaded as PDF reports.

The default workflow uses deterministic NLP and curated rules; the application does not require an LLM API to operate. The external LLM recommendation path is optional and is only used when both its feature flag and API key are configured.

## 2. Main user flow

1. Open the React client and navigate to Upload.
2. Select a PDF or DOCX resume (default maximum 5 MB), optionally enter a target role and job description, and submit.
3. The Flask API validates and temporarily stages the upload.
4. Text is extracted and normalized; the pipeline detects sections, skills, content-quality indicators, job keywords, and skill matches.
5. Weighted scores and recommendations are created and saved as structured analysis data.
6. The client shows the result. Dashboard and History retrieve saved records; a result report can be downloaded or an analysis deleted.

Client routes are `/`, `/dashboard`, `/upload`, `/analyses/:id`, `/history`, and `/about`.

## 3. Architecture

```text
React 19 + Vite browser client
  Pages, hooks, Axios API service
          | HTTP /api (Vite proxy in development)
          v
Flask REST API
  upload validation -> parser -> NLP / section / skills / JD matching
  -> scoring -> feedback -> SQLAlchemy persistence
          |                               |
          v                               v
SQLite database                    ReportLab PDF report
```

### Frontend

The React application uses React Router for page navigation, Axios for API requests, Recharts for dashboard visualizations, Lucide icons, and Tailwind CSS. `frontend/src/services/api.js` reads `VITE_API_BASE_URL` and defaults to `/api`; requests have a 60-second timeout. The Vite development server proxies `/api` to Flask.

### Backend

`backend/run.py` starts the Flask app factory in `backend/app/__init__.py`. Flask-CORS permits configured origins. Routes live in `backend/app/routes`; analysis logic is separated into services; SQLAlchemy models are in `backend/app/models`.

### Persistence and file lifecycle

SQLite is the default database, stored under `backend/instance`. `ResumeAnalysis` records the original display filename, file type and size, target role, timestamps, scores, and structured analysis fields. Recommendations are child records with cascade deletion. Raw resume text and the original uploaded file are not retained by the analysis pipeline: upload files are staged in a temporary directory that is removed when analysis completes. The database does retain the filename and extracted/derived analysis fields, which may contain resume-related information.

## 4. Analysis pipeline

The pipeline in `backend/app/services/analyzer_pipeline.py` performs these steps:

1. **Parse:** PyMuPDF reads PDF page text; python-docx reads DOCX paragraphs and table cells. DOCX list markers are preserved. The parser rejects documents without enough extractable text; scanned image-only PDFs need OCR before upload.
2. **Detect sections:** Identify Contact Information, Professional Summary, Education, Technical Skills, Soft Skills, Work Experience, Projects, Certifications, and Achievements.
3. **Extract skills:** Match a curated skills catalogue and normalize known aliases, such as `js` to JavaScript and `k8s` to Kubernetes. Skills found in Work Experience or Projects are marked as demonstrated; skills found only in a skills list are listed-only.
4. **Analyze job description:** Parse required and preferred skill cues, salient keywords, and experience indicators. Matching uses catalogued skill detection and local token/TF-IDF similarity logic; results are heuristic signals, not a hiring decision.
5. **Measure content quality:** Count words, bullets, strong action verbs, quantified achievement patterns, and weak/passive phrases. A weighted rule produces the content-quality score.
6. **Score:** Combine the available components with configurable weights and return a component-by-component explanation.
7. **Recommend:** Produce strengths, weaknesses, an improvement checklist, and prioritized recommendations. Rule-based feedback is the default; optional LLM output may add recommendations when enabled and configured.
8. **Persist:** Save structured results and recommendation records. PDF reports are generated on demand from a saved analysis.

## 5. Scoring

### With a job description

The default configured weights are:

| Component | Weight | Meaning |
|---|---:|---|
| Section completeness | 25% | Presence of the nine standard sections |
| Job keyword alignment | 35% | Coverage of salient terms from the job description |
| Skills alignment | 25% | Weighted match of required and preferred skills |
| Content quality | 15% | Length, action verbs, quantified achievements, bullets, and passive phrasing |

The overall score is the weighted mean of component scores. Weights are normalized to their total. The displayed Job Match percentage combines keyword and skill alignment using their relative weights. Demonstrated skills receive full matching credit; skills present only in a skills list receive 75% credit.

### Without a job description

Job Match and Skills Match are `null` and are shown as unavailable. The readiness score uses only Section Completeness and Content Quality, renormalized across those two configured weights. The API includes an explanation and component breakdown; it does not invent a job match.

### Interpretation limits

Scores are heuristic indicators derived from extracted text and curated rules. They do not establish a candidate's actual ability, verify claims, predict hiring outcomes, or replace human review. Extraction and section detection can miss content when a resume uses unusual formatting or terminology.

## 6. API summary

Local backend base URL: `http://127.0.0.1:5000`. All routes are under `/api`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service and database status |
| POST | `/analyze` | Upload and analyze a resume (`multipart/form-data`) |
| GET | `/analyses` | List saved summaries and dashboard statistics |
| GET | `/analyses/{id}` | Retrieve one full analysis |
| DELETE | `/analyses/{id}` | Delete analysis and its recommendations |
| GET | `/analyses/{id}/report` | Download generated PDF report |

For `POST /analyze`, send `file` (or `resume`) as PDF/DOCX, optional `target_job_role` (up to 200 characters), optional `job_description` (up to 30,000 characters), and optionally the four `weight_*` form values. Individual custom weights must be from 0 through 100 and their total must be positive. The route normalizes weights; a total of exactly 100 is not required by the implementation.

Typical errors include 400 for missing/invalid inputs, 413 for oversized uploads, 415 for unsupported extensions, 422 for unreadable or textless documents, 404 for missing records, and 500 for unexpected persistence or server errors. See [API Documentation](api-documentation.md) for response details.

## 7. Configuration and local development

The project root `.env.example` lists configuration variables. Environment variables may also be loaded from `backend/.env`.

| Variable | Default / purpose |
|---|---|
| `DATABASE_URL` | SQLite file under `backend/instance` if unset |
| `MAX_UPLOAD_SIZE_MB` | 5 MB minimum 1 MB |
| `CORS_ORIGINS` | localhost and 127.0.0.1 Vite origins |
| `WEIGHT_SECTION_COMPLETENESS` | 25 |
| `WEIGHT_KEYWORD_ALIGNMENT` | 35 |
| `WEIGHT_SKILLS_ALIGNMENT` | 25 |
| `WEIGHT_CONTENT_QUALITY` | 15 |
| `ENABLE_LLM_FEEDBACK` | `false` |
| `OPENAI_API_KEY` | Empty; only needed for optional feedback |
| `SECRET_KEY` | Random process value if unset; set a stable secret for deployments |
| `VITE_API_BASE_URL` | Frontend setting; defaults to `/api` |

### Start locally

```powershell
# Terminal 1
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py

# Terminal 2
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Configure the frontend API base URL if the backend is not reachable through the development proxy. Use a production WSGI server and a production frontend build for deployment; `python run.py` is the development entry point.

## 8. Technology inventory

- **Frontend:** React 19, Vite, React Router, Tailwind CSS, Axios, Recharts, Lucide React.
- **Backend:** Python, Flask, Flask-CORS, Flask-SQLAlchemy, SQLAlchemy, PyMuPDF, python-docx, NLTK, ReportLab, python-dotenv.
- **Database:** SQLite by default; a SQLAlchemy database URL can be configured.
- **Tests:** pytest backend tests; frontend provides a Vite production build script.

## 9. Source map

| Area | Important files |
|---|---|
| Application creation and settings | `backend/app/__init__.py`, `backend/app/config.py`, `backend/run.py` |
| REST routes | `backend/app/routes/health.py`, `backend/app/routes/analyses.py` |
| Pipeline and analysis rules | `backend/app/services/analyzer_pipeline.py`, `resume_parser.py`, `section_detector.py`, `skills_extractor.py`, `jd_analyzer.py`, `matcher.py`, `scoring_engine.py`, `feedback_engine.py`, `nlp_processor.py` |
| Upload and report generation | `backend/app/services/file_validator.py`, `report_generator.py`, `backend/app/utils/security.py` |
| Data model | `backend/app/models/analysis.py` |
| Client routes and pages | `frontend/src/App.jsx`, `frontend/src/pages/` |
| API client | `frontend/src/services/api.js` |
| Automated tests | `backend/tests/` |

## 10. Verification record

The repository's existing [testing report](testing-report.md) records 15 passing backend tests, a successful frontend production build, and a live frontend/backend workflow check. This documentation describes code and repository records; it does not claim a new test run for this documentation update.
