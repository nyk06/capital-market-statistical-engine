from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings
from app.core.safety import assert_research_only

assert_research_only()

app = FastAPI(
    title="Capital Market Statistical Engine API",
    version=settings.api_version,
    description="Research-only statistical-financial decision-support API.",
)

app.include_router(router)

# Backward-compatible root health endpoint.
@app.get("/health")
def health():
    return {"status": "ok", "api_version": settings.api_version, "live_trading": settings.allow_live_trading}
