from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    api_version: str = "2.0.0"
    default_benchmark: str = "SPY"
    allow_live_trading: bool = False
    log_level: str = "INFO"


settings = Settings()
