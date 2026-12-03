"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for Cardex AU."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    app_name: str = "Cardex AU"
    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    database_url: PostgresDsn = Field(
        default=PostgresDsn("postgresql+psycopg://cardex:cardex@localhost:5432/cardex"),
        alias="DATABASE_URL",
    )
    db_pool_size: int = Field(default=5, alias="DB_POOL_SIZE", ge=1, le=50)
    db_max_overflow: int = Field(default=10, alias="DB_MAX_OVERFLOW", ge=0, le=50)
    db_pool_timeout_seconds: float = Field(
        default=5.0,
        alias="DB_POOL_TIMEOUT_SECONDS",
        gt=0,
    )
    health_ready_timeout_seconds: float = Field(
        default=2.0,
        alias="HEALTH_READY_TIMEOUT_SECONDS",
        gt=0,
        le=30,
    )

    @property
    def database_url_str(self) -> str:
        """Return the database URL as a plain string for SQLAlchemy."""
        return str(self.database_url)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
