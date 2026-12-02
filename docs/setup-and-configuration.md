# Local Setup and Configuration

## Prerequisites

- Python compatible with the pinned backend dependencies (the repository README lists Python 3.14).
- Node.js and npm compatible with the installed Vite toolchain.
- PowerShell on Windows, or a shell with equivalent virtual-environment commands.

## Install

From the repository root:

```powershell
Copy-Item .env.example .env
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..\frontend
npm install
```

The root `.env.example` is optional; defaults are provided in the app configuration. Settings are read from `backend/.env` and the project root `.env`.

## Run in development

Use two terminals:

```powershell
# Terminal 1
cd backend
.\venv\Scripts\python.exe run.py
```

```powershell
# Terminal 2
cd frontend
npm run dev
```

Browse to `http://localhost:5173`. Flask listens on port 5000 by default. Vite's `/api` proxy forwards API requests to the backend. See `frontend/vite.config.js` to confirm or adjust the proxy target.

## Settings

| Variable | Use |
|---|---|
| `DATABASE_URL` | SQLAlchemy URL; default is local SQLite in `backend/instance` |
| `MAX_UPLOAD_SIZE_MB` | Maximum resume size, default 5 MB, parsed with a minimum of 1 MB |
| `CORS_ORIGINS` | Comma-separated permitted browser origins |
| `WEIGHT_SECTION_COMPLETENESS` | Default score weight, 25 |
| `WEIGHT_KEYWORD_ALIGNMENT` | Default score weight, 35 |
| `WEIGHT_SKILLS_ALIGNMENT` | Default score weight, 25 |
| `WEIGHT_CONTENT_QUALITY` | Default score weight, 15 |
| `ENABLE_LLM_FEEDBACK` | Enables the optional LLM feedback path only when `OPENAI_API_KEY` is also present |
| `OPENAI_API_KEY` | Key for optional external feedback; leave empty for fully local rule-based feedback |
| `SECRET_KEY` | Flask secret; configure a stable random value outside development |
| `VITE_API_BASE_URL` | Frontend API base URL, default `/api` |

Weights are combined proportionally in scoring; per-request overrides are accepted as multipart fields. The implementation validates each submitted weight from 0 to 100 and requires a positive total, then normalizes the total for calculation.

## Deployment notes

`python run.py` is intended for local development. For deployment, use a production WSGI server, serve the built frontend through a suitable static host or reverse proxy, configure the exact CORS origin(s), provide a persistent database URL, set a stable secret, and apply normal network, backup, and access controls. This project does not include a production deployment manifest or authentication/authorization layer. Protect the stored analysis database because it contains filenames and derived resume data.

## Existing verification

The repository's `docs/testing-report.md` records a prior backend test run and frontend build. To repeat them:

```powershell
backend\venv\Scripts\pytest.exe backend\tests -v
cd frontend
npm run build
```
