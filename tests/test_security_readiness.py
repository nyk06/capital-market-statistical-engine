import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.auth import require_api_key
from app.core.config import Settings
from app.core.safety import validate_security_config
from app.main import app


def test_cors_is_restrictive_by_default():
    middleware = [item for item in app.user_middleware if item.cls.__name__ == "CORSMiddleware"]
    assert len(middleware) == 1
    assert middleware[0].kwargs["allow_origins"] == []
    assert middleware[0].kwargs["allow_methods"] == ["GET", "POST"]


def test_settings_parse_cors_origins_from_comma_separated_env_value():
    settings = Settings(cors_allowed_origins="https://example.com, https://chat.openai.com")
    assert settings.cors_allowed_origins == ["https://example.com", "https://chat.openai.com"]


def test_settings_reject_unknown_environment_and_placeholder_secret():
    with pytest.raises(ValidationError):
        Settings(app_env="unsafe")
    with pytest.raises(ValidationError):
        Settings(gpt_actions_api_key="changeme")


def test_production_api_key_auth_requires_key(monkeypatch):
    from app.core import safety

    production_settings = Settings(app_env="production", api_key_auth_enabled=True)
    monkeypatch.setattr(safety, "settings", production_settings)
    with pytest.raises(RuntimeError, match="GPT_ACTIONS_API_KEY"):
        validate_security_config()


def test_no_broker_execution_or_live_order_endpoints_are_present():
    route_paths = {route.path.lower() for route in app.routes}
    forbidden_fragments = ["broker", "order", "execute", "trade", "buy", "sell"]
    assert not any(
        fragment in path
        for path in route_paths
        for fragment in forbidden_fragments
        if path.startswith("/v1")
    )


def test_api_key_auth_allows_requests_when_disabled(monkeypatch):
    from app.core import auth

    monkeypatch.setattr(auth, "settings", Settings(api_key_auth_enabled=False))
    assert require_api_key(None) is None


def test_api_key_auth_rejects_missing_or_wrong_key_when_enabled(monkeypatch):
    from app.core import auth

    monkeypatch.setattr(
        auth,
        "settings",
        Settings(api_key_auth_enabled=True, gpt_actions_api_key="correct-key"),
    )
    with pytest.raises(HTTPException) as missing:
        require_api_key(None)
    assert missing.value.status_code == 401
    with pytest.raises(HTTPException) as wrong:
        require_api_key("wrong-key")
    assert wrong.value.status_code == 401


def test_api_key_auth_accepts_matching_key_when_enabled(monkeypatch):
    from app.core import auth

    monkeypatch.setattr(
        auth,
        "settings",
        Settings(api_key_auth_enabled=True, gpt_actions_api_key="correct-key"),
    )
    assert require_api_key("correct-key") is None
