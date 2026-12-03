"""Configuration tests."""

from __future__ import annotations

import pytest

from app.core.config import Settings


def test_settings_defaults() -> None:
    settings = Settings(
        DATABASE_URL="postgresql+psycopg://cardex:cardex@localhost:5432/cardex"
    )
    assert settings.app_name == "Cardex AU"
    assert settings.app_env == "development"
    assert "postgresql+psycopg://" in settings.database_url_str
    assert settings.health_ready_timeout_seconds == 2.0


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:pass@db:5432/cardex",
    )
    monkeypatch.setenv("HEALTH_READY_TIMEOUT_SECONDS", "1.5")

    settings = Settings()
    assert settings.app_env == "test"
    assert settings.log_level == "DEBUG"
    assert settings.database_url_str.endswith("/cardex")
    assert settings.health_ready_timeout_seconds == 1.5
