from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings
from app.core.safety import validate_security_config

validate_security_config()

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

# Backward-compatible root health endpoint.
@app.get("/health")
def health():
    return {"status": "ok", "api_version": settings.api_version, "live_trading": settings.allow_live_trading}
