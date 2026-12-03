"""Shared pytest fixtures."""

from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.db.session import reset_engine
from app.main import create_app


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> Generator[None]:
    get_settings.cache_clear()
    reset_engine()
    yield
    get_settings.cache_clear()
    reset_engine()


@pytest.fixture
def settings() -> Settings:
    """Settings suitable for local tests (may point at disposable Postgres)."""
    return Settings(
        APP_ENV="test",
        LOG_LEVEL="WARNING",
        DATABASE_URL=os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg://cardex:cardex@localhost:5432/cardex",
        ),
        HEALTH_READY_TIMEOUT_SECONDS=2.0,
    )


@pytest.fixture
def client(settings: Settings) -> Generator[TestClient]:
    """HTTP test client for the FastAPI app (no DB required for most routes)."""
    application = create_app(settings)
    with TestClient(application) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://cardex:cardex@localhost:5432/cardex",
    )


@pytest.fixture
def db_engine(database_url: str) -> Generator[Engine]:
    """Engine connected to disposable Postgres; skipped if unreachable."""
    engine = create_engine(database_url, pool_pre_ping=True, future=True)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001 — intentional skip gate
        engine.dispose()
        pytest.skip(f"PostgreSQL unavailable for integration tests: {exc}")
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Generator[Session]:
    factory = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)
    session = factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
