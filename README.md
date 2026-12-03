# AI-Powered Test Case Generator

React + TypeScript + Vite frontend; Python + FastAPI + Pydantic backend; Google Gemini for structured test-case generation.

## Phase 2: Gemini integration
- Uses Google's official `google-genai` Python SDK.
- Gemini structured JSON is validated with the Pydantic test-case schema.
- The API key is read only by the backend from `GEMINI_API_KEY`.
- Default model: `gemini-3.8-flash`; override with `GEMINI_MODEL`.
- Each test case contains the 12 fields in the SRS.
- All generated cases are drafts and require human review.
- Requirement content is sent to Google Gemini for processing. Do not submit secrets, credentials, personal data, or confidential client information.

## Run backend (PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
$env:GEMINI_API_KEY="YOUR_KEY_HERE"
$env:GEMINI_MODEL="gemini-3.8-flash"
uvicorn backend.main:app --reload --port 8000
```

Get an API key from [Google AI Studio](https://aistudio.google.com/app/apikey). Do not put the key in frontend code, Vite variables, GitHub, or chat.

## Run frontend (second terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. API docs: http://localhost:8000/docs.

## API
- `GET /api/health`
- `POST /api/validate`
- `POST /api/risks`
- `POST /api/generate`

## MVP limitations
CRUD, approval workflow, filters, exports, authentication, persistence, rate limiting, and production deployment are not included yet.
