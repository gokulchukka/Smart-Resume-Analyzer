# Smart Resume Analyzer with AI-Based Feedback (ResumeIQ)

An intelligent full-stack web application that parses PDF and DOCX resumes, audits structural section completeness, extracts and normalizes technical and soft skills, compares candidate qualifications against target job descriptions, calculates transparent weighted scores, and generates downloadable PDF feedback reports.

---

## Project Folder Structure

```text
Smart-Resume-Analyzer/
├── frontend/
│   ├── src/
│   │   ├── components/         # Navbar, Footer, ScoreRing, ConfirmModal
│   │   ├── pages/              # Landing, Dashboard, Upload, Results, History, About
│   │   ├── services/           # Axios REST API client
│   │   ├── hooks/              # useAnalyses, useToast
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── .env.example
├── backend/
│   ├── app/
│   │   ├── routes/             # /api/health, /api/analyze, /api/analyses/*
│   │   ├── services/           # Validator, Parser, NLP, Section, Skills, JD, Matcher, Scorer, Feedback, PDF
│   │   ├── models/             # SQLAlchemy ResumeAnalysis & AnalysisRecommendation
│   │   ├── utils/              # Security sanitization & text normalization
│   │   ├── config.py
│   │   └── __init__.py
│   ├── tests/                  # Pytest automated test suite
│   ├── requirements.txt
│   └── run.py
├── docs/
│   ├── api-documentation.md
│   └── testing-report.md
├── .env.example
├── .gitignore
└── README.md
```

---

## Implemented Features

1. **Secure Resume Upload & Validation**: Accepts `.pdf` and `.docx`, validates magic bytes (`%PDF-`, ZIP + `word/document.xml`), enforces configurable file size limits (`MAX_UPLOAD_SIZE_MB=5`), sanitizes filenames against path traversal, and deletes temporary uploads immediately after parsing.
2. **Real Document Extraction**: Extracts text from multi-page PDFs via **PyMuPDF** (`fitz`) and DOCX paragraphs/tables via **python-docx**, normalizing whitespace and rejecting empty/image-only files.
3. **9-Section Structural Audit**: Detects Contact Information, Professional Summary, Education, Technical Skills, Soft Skills, Work Experience, Projects, Certifications, and Achievements.
4. **Skills Extraction & Proficiency Context**: Configurable skills dictionary (`skills_catalog.py`) with synonym mapping (e.g., `js` → `JavaScript`, `postgres` → `PostgreSQL`, `k8s` → `Kubernetes`, `py` → `Python`). Distinguishes skills demonstrated in Work Experience/Projects (100% alignment credit) from skills listed only in a Skills section (75% partial credit).
5. **Job Description Analysis & Matching**: Extracts required vs. preferred skills, important domain keywords (unigrams/bigrams), and years-of-experience indicators.
6. **Transparent Scoring Engine**:
   - **With Job Description**:
     - Section Completeness: **25%**
     - Job Keyword Alignment: **35%**
     - Skills Alignment: **25%**
     - Content Quality Indicators: **15%**
   - **Without Job Description**: Job Match % and Skills Match % are **not calculated** (`null` / `N/A`), and readiness is computed strictly from renormalized Section Completeness and Content Quality weights, with full formula explanation.
7. **Honest AI-Based Recommendations**: Generates prioritized recommendations, strengths, weaknesses, and an interactive improvement checklist grounded strictly in extracted findings (never recommends fabricating skills or experience).
8. **Downloadable PDF Reports**: Generates styled multi-section PDF reports via **ReportLab**.
9. **SQLite + SQLAlchemy Persistence**: Stores analysis metadata and linked `AnalysisRecommendation` records with cascade deletion while avoiding unnecessary retention of raw resume text or personal contact PII.

---

## Technology Stack

- **Frontend**: React 19, Vite, Tailwind CSS, React Router, Recharts, Lucide React, Axios
- **Backend**: Python 3.14, Flask 3.1, Flask-CORS, Flask-SQLAlchemy, SQLAlchemy 2.0, ReportLab, PyMuPDF, python-docx, NLTK
- **Database**: SQLite
- **Testing**: Pytest

---

## Installation & Setup

### 1. Environment Variables
Copy `.env.example` to `.env` (optional—sensible defaults are provided):
```bash
cp .env.example .env
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

---

## Running the Application

Start both servers in separate terminals from the project root:

**Terminal 1 — Backend (http://127.0.0.1:5000):**
```bash
cd backend
.\venv\Scripts\python.exe run.py
```

**Terminal 2 — Frontend (http://localhost:5173):**
```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Running Tests

**Backend automated tests:**
```bash
backend\venv\Scripts\pytest.exe backend\tests -v
```

**Frontend production build check:**
```bash
cd frontend
npm run build
```

---

## API Endpoints

See [docs/api-documentation.md](docs/api-documentation.md) for request/response schemas and status codes:
- `GET /api/health`
- `POST /api/analyze`
- `GET /api/analyses`
- `GET /api/analyses/<id>`
- `DELETE /api/analyses/<id>`
- `GET /api/analyses/<id>/report`

## Project Documentation

For the implementation guide and companion files, see [Project Documentation](docs/README.md). It links the technical documentation, user guide, local setup and configuration, API reference, testing report, PDF overview, and editable PowerPoint presentation.
