from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
    app_env: str = "development"
    database_path: str = "data/router.db"
    model_config_path: str = "config/models.yaml"
    provider_mode: str = "mock"
    request_timeout_seconds: float = 15.0
    max_retries: int = 2
    log_level: str = "INFO"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def resolve(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else ROOT / path

@lru_cache
def get_settings() -> Settings:
    return Settings()
