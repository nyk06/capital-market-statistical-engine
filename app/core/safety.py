from app.core.config import settings


def assert_research_only() -> None:
    if settings.allow_live_trading:
        raise RuntimeError("Live trading is not allowed in this research-only engine.")


def validate_security_config() -> None:
    assert_research_only()
    if settings.app_env == "production" and settings.api_key_auth_enabled and not settings.gpt_actions_api_key:
        raise RuntimeError("GPT_ACTIONS_API_KEY is required when API key auth is enabled in production.")
