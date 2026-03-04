"""
main.py
-------
FastAPI application entry point.
Registers all routers, configures CORS, and exposes a health-check endpoint.
"""

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from app.config import settings
from app.routers import validate, prompt_test, providers

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "A unified platform for validating, monitoring, and evaluating AI API keys. "
        "Supports OpenAI, Google Gemini, Anthropic Claude, and Hugging Face."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─────────────── CORS ────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────── Routers ─────────────────────────────────────────────────────
app.include_router(validate.router)
app.include_router(prompt_test.router)
app.include_router(providers.router)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


# ─────────────── Health Check ────────────────────────────────────────────────
@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "app": settings.app_name, "version": settings.app_version}


@app.get("/", tags=["System"])
async def root():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)

    return {
        "message": f"Welcome to {settings.app_name} API",
        "docs": "/docs",
        "version": settings.app_version,
    }


@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(full_path: str):
    if full_path.startswith(("api", "docs", "redoc", "openapi.json", "health")):
        raise HTTPException(status_code=404, detail="Not Found")

    requested_path = FRONTEND_DIST / full_path
    if requested_path.is_file():
        return FileResponse(requested_path)

    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)

    raise HTTPException(status_code=404, detail="Frontend build not found. Run frontend build first.")
