"""Application factory and error handling tests."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_openapi_available_without_database(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    payload = response.json()
    assert payload["info"]["title"] == "Cardex AU"
    assert "/health/live" in payload["paths"]
    assert "/health/ready" in payload["paths"]


def test_docs_available_without_database(client: TestClient) -> None:
    response = client.get("/docs")
    assert response.status_code == 200


def test_http_exception_returns_json_without_stack(settings: Settings) -> None:
    application = create_app(settings)
    probe = APIRouter()

    @probe.get("/_test/boom")
    def boom() -> None:
        raise HTTPException(status_code=404, detail="not found")

    application.include_router(probe)

    with TestClient(application, raise_server_exceptions=False) as client:
        response = client.get("/_test/boom")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "http_error"
    assert body["error"]["message"] == "not found"
    assert "traceback" not in response.text.lower()


def test_unhandled_exception_hides_internals(settings: Settings) -> None:
    application = create_app(settings)
    probe = APIRouter()

    @probe.get("/_test/crash")
    def crash() -> None:
        raise RuntimeError("secret internals")

    application.include_router(probe)

    with TestClient(application, raise_server_exceptions=False) as client:
        response = client.get("/_test/crash")

    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "internal_error"
    assert "secret internals" not in response.text
    assert "traceback" not in response.text.lower()


def test_v1_router_scaffold_has_no_product_routes(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for planned in (
        "/v1/institutions",
        "/v1/cards",
        "/v1/offers",
    ):
        assert planned not in paths
