# AI-Powered Test Case Generator — MVP Scaffold

React + TypeScript + Vite frontend; Python + FastAPI + Pydantic backend.

## Status
Runnable foundation with demo generation only. Gemini is NOT connected. Generated cases are placeholders, not approved QA output.

## Run backend (PowerShell)
```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --port 8000
```

## Run frontend
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and API docs at http://localhost:8000/docs. Keep secrets in backend environment variables; never commit `.env`.