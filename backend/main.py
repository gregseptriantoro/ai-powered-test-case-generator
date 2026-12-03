import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Vercel uses backend/ as the project root, while local tests import backend.main.
# Support both import contexts without changing the application routes.
try:
    from backend.app.routes import router
except ModuleNotFoundError:
    from app.routes import router

app = FastAPI(title="AI Test Case Generator API", version="0.2.0")

configured_origins = os.getenv("FRONTEND_ORIGINS", os.getenv("FRONTEND_ORIGIN", ""))
allowed_origins = [
    origin.strip().rstrip("/")
    for origin in configured_origins.split(",")
    if origin.strip()
]
if not allowed_origins:
    allowed_origins = ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(router, prefix="/api")
