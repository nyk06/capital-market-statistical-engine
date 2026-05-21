from app.core.config import settings


def assert_research_only() -> None:
    if settings.allow_live_trading:
        raise RuntimeError("Live trading is not allowed in this research-only engine.")
