"""Health endpoint tests."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError


def test_live_returns_ok(client: TestClient) -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_ok_when_database_available(client: TestClient) -> None:
    mock_connection = MagicMock()
    mock_connection.__enter__.return_value = mock_connection
    mock_connection.__exit__.return_value = False
    mock_engine = MagicMock()
    mock_engine.connect.return_value = mock_connection

    with patch("app.api.health.get_engine", return_value=mock_engine):
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert mock_connection.execute.call_count == 2


def test_ready_returns_503_when_database_unavailable(client: TestClient) -> None:
    with patch(
        "app.api.health.get_engine",
        side_effect=OperationalError("SELECT 1", {}, Exception("boom")),
    ):
        response = client.get("/health/ready")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unavailable"
    assert body["detail"] == "database_unreachable"
