"""Versioned public API router scaffold for /v1."""

from fastapi import APIRouter

api_router = APIRouter(prefix="/v1")

# Phase 1 intentionally leaves /v1 empty. Product, institution and offer
# endpoints are planned for later phases and must not be claimed as available.
