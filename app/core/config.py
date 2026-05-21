from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ALLOWED_ENVS = {"development", "test", "staging", "production"}
ALLOWED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    api_version: str = "2.0.0"
    default_benchmark: str = "SPY"
    allow_live_trading: bool = False
    log_level: str = "INFO"
    cors_allowed_origins: list[str] = Field(default_factory=list)
    api_key_auth_enabled: bool = False
    gpt_actions_api_key: str | None = None

    @field_validator("app_env")
    @classmethod
    def app_env_must_be_known(cls, value: str) -> str:
        normalized = value.lower()
        if normalized not in ALLOWED_ENVS:
            raise ValueError(f"APP_ENV must be one of {sorted(ALLOWED_ENVS)}")
        return normalized

    @field_validator("log_level")
    @classmethod
    def log_level_must_be_known(cls, value: str) -> str:
        normalized = value.upper()
        if normalized not in ALLOWED_LOG_LEVELS:
            raise ValueError(f"LOG_LEVEL must be one of {sorted(ALLOWED_LOG_LEVELS)}")
        return normalized

    @field_validator("cors_allowed_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            if not value.strip():
                return []
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("gpt_actions_api_key")
    @classmethod
    def api_key_must_not_be_placeholder(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if stripped.lower() in {"", "changeme", "secret", "placeholder"}:
            raise ValueError("GPT_ACTIONS_API_KEY must not be an empty or placeholder value")
        return stripped


settings = Settings()
