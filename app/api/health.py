"""Liveness and readiness health endpoints."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.db.session import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health/live")
def live() -> dict[str, str]:
    """Process liveness probe — does not touch the database."""
    return {"status": "ok"}


@router.get("/health/ready")
def ready(response: Response) -> dict[str, Any]:
    """Readiness probe — verifies PostgreSQL with a bounded timeout."""
    settings = get_settings()
    timeout = settings.health_ready_timeout_seconds
    try:
        engine = get_engine(settings)
        with engine.connect() as connection:
            connection.execute(
                text("SET LOCAL statement_timeout = :timeout_ms"),
                {"timeout_ms": int(timeout * 1000)},
            )
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Readiness check failed")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable", "detail": "database_unreachable"}
    except Exception:
        logger.exception("Unexpected readiness failure")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable", "detail": "database_unreachable"}

    return {"status": "ok"}
