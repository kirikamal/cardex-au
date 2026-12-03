"""Institution model and schema smoke tests against disposable Postgres."""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.institution import Institution


def _institutions_table_exists(engine: Engine) -> bool:
    inspector = inspect(engine)
    return "institutions" in inspector.get_table_names()


def test_institutions_table_shape(db_engine: Engine) -> None:
    if not _institutions_table_exists(db_engine):
        pytest.skip("institutions table missing — run alembic upgrade head first")

    inspector = inspect(db_engine)
    columns = {column["name"] for column in inspector.get_columns("institutions")}
    assert columns == {"id", "slug", "name", "created_at", "updated_at"}

    unique = inspector.get_unique_constraints("institutions")
    unique_cols = {tuple(constraint["column_names"]) for constraint in unique}
    # UniqueConstraint may also appear as a unique index depending on dialect.
    indexes = inspector.get_indexes("institutions")
    indexed_unique = {
        tuple(index["column_names"]) for index in indexes if index.get("unique")
    }
    assert ("slug",) in unique_cols or ("slug",) in indexed_unique


def test_institution_insert_and_slug_uniqueness(db_session: Session) -> None:
    engine = db_session.get_bind()
    assert engine is not None
    if not _institutions_table_exists(engine):  # type: ignore[arg-type]
        pytest.skip("institutions table missing — run alembic upgrade head first")

    slug = f"test-bank-{uuid.uuid4().hex[:8]}"
    first = Institution(slug=slug, name="Test Bank")
    db_session.add(first)
    db_session.commit()
    db_session.refresh(first)

    assert first.id is not None
    assert first.created_at is not None
    assert first.updated_at is not None

    duplicate = Institution(slug=slug, name="Duplicate Bank")
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    # Cleanup the inserted row so repeated local runs stay tidy.
    db_session.execute(
        text("DELETE FROM institutions WHERE slug = :slug"),
        {"slug": slug},
    )
    db_session.commit()
