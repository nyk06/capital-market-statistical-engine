from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import settings
from app.core.safety import validate_security_config

validate_security_config()

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="Capital Market Statistical Engine API",
    version=settings.api_version,
    description="Research-only statistical-financial decision-support API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)

app.include_router(router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/app", include_in_schema=False)
def web_app():
    return FileResponse(STATIC_DIR / "index.html")

# Backward-compatible root health endpoint.
@app.get("/health")
def health():
    return {"status": "ok", "api_version": settings.api_version, "live_trading": settings.allow_live_trading}
