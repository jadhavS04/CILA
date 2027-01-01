from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CILA_", env_file=".env", extra="ignore"
    )

    env: str = "development"
    database_url: str = "sqlite:///./cila.db"
    provider_config: str = "config/providers.yaml"
    api_key: str = ""
    allowed_origins: str = "http://localhost:8501"
    request_timeout_seconds: float = Field(default=90, gt=0, le=600)
    source_verification_timeout_seconds: float = Field(default=8, gt=0, le=30)
    max_concurrent_teachers: int = Field(default=8, ge=1, le=64)
    embedding_model: str = ""
    log_level: str = "INFO"

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


settings = Settings()
