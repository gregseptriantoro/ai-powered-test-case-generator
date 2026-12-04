# AI-Powered Test Case Generator

React + TypeScript + Vite frontend; Python + FastAPI + Pydantic backend; Google Gemini for structured test-case generation.

## Phase 2: Gemini integration
- Uses Google's official `google-genai` Python SDK.
- Gemini structured JSON is validated with the Pydantic test-case schema.
- The API key is read only by the backend from `GEMINI_API_KEY`.
- Configured model: `gemini-3.5-flash`; override with `GEMINI_MODEL`.
- Each test case contains the 12 fields in the SRS.
- All generated cases are drafts and require human review.
- Requirement content is sent to Google Gemini for processing. Do not submit secrets, credentials, personal data, or confidential client information.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
$env:GEMINI_API_KEY="YOUR_KEY_HERE"
$env:GEMINI_MODEL="gemini-3.5-flash"
uvicorn backend.main:app --reload --port 8000
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs: http://localhost:8000/docs.

For local frontend development, leave `VITE_API_BASE_URL` unset; Vite proxies `/api` to the local backend.

## Deploy to Vercel

This repository is a monorepo with two independently deployable Vercel projects. Import the same GitHub repository twice and use the following settings.

### 1. Backend project

- Project name: `testcraft-ai-api`
- Git repository: `gregseptriantoro/ai-powered-test-case-generator`
- Production branch: `feature/initial-mvp-scaffold`
- Root Directory: `backend`
- Framework: Vercel should detect FastAPI / Python automatically.
- Build command and output directory: leave at the detected defaults.

The backend entrypoint is `backend/main.py` (seen as `main.py` from the configured Root Directory). Python dependencies are listed in `backend/requirements.txt`.

Add these backend Environment Variables for Production and Preview as appropriate:

| Name | Value |
| --- | --- |
| `GEMINI_API_KEY` | Your Google AI Studio API key |
| `GEMINI_MODEL` | `gemini-3.5-flash` |
| `FRONTEND_ORIGIN` | Exact deployed frontend origin, e.g. `https://your-frontend.vercel.app` |

Do not add the Gemini key to frontend settings, source code, or any `VITE_*` variable.

After deploying, verify `https://YOUR-BACKEND.vercel.app/api/health` returns JSON with `"status": "ok"`.

### 2. Frontend project

- Project name: `testcraft-ai`
- Git repository: `gregseptriantoro/ai-powered-test-case-generator`
- Production branch: `feature/initial-mvp-scaffold`
- Root Directory: `frontend`
- Framework Preset: Vite
- Build command: `npm run build`
- Output Directory: `dist`

Add this frontend Environment Variable for Production and Preview:

| Name | Value |
| --- | --- |
| `VITE_API_BASE_URL` | Exact backend origin, e.g. `https://your-backend.vercel.app` |

The value must be the backend origin only, without a trailing slash or `/api` suffix.

Deploy the frontend after setting the backend URL. If you change an environment variable later, redeploy the relevant project for the change to take effect.

### 3. Deployment verification

1. Open the backend `/api/health` endpoint.
2. Open the frontend Vercel URL.
3. Submit a non-confidential sample requirement of at least 30 characters.
4. Generate test cases and confirm that the 12-field response appears.
5. Check the browser developer console and Vercel function logs if an error occurs.

For Preview deployments, set the matching frontend origin in the backend's `FRONTEND_ORIGINS` variable (comma-separated origins) if you want preview URLs to call the API.

## API
- `GET /api/health`
- `POST /api/validate`
- `POST /api/risks`
- `POST /api/generate`

## MVP limitations
CRUD, approval workflow, filters, exports, authentication, persistence, and rate limiting are not included yet.
