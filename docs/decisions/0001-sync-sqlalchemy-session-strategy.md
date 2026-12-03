# ADR 0001 — Sync SQLAlchemy Session Strategy

- **Status:** Accepted
- **Date:** 2026-03-26
- **Phase:** 1 — Foundation

## Context

Cardex AU needs a PostgreSQL persistence strategy for Phase 1. FastAPI is async-capable, and SQLAlchemy 2 supports both sync and async engines. Mixing sync sessions inside async route handlers risks blocking the event loop. Creating the database engine at import time also makes OpenAPI documentation and lightweight process starts depend on PostgreSQL availability.

## Decision

Use SQLAlchemy 2's **synchronous** engine and `Session` with the **psycopg 3** driver (`postgresql+psycopg://`).

- Create the engine **lazily** on first use so application import, `/docs`, and `/health/live` work without a live database.
- Provide a request-scoped `get_db_session` dependency that yields a sync `Session` and always closes it.
- Use **sync FastAPI route handlers** (or sync dependencies) for database-backed paths so FastAPI runs them in its thread pool.
- Manage schema exclusively with **Alembic**. Do not use `Base.metadata.create_all()` for production schema creation.

## Alternatives considered

1. **Async SQLAlchemy + asyncpsycopg** — Better for high-concurrency I/O-bound APIs, but adds complexity and async session lifecycle rules. Deferred until there is a demonstrated need.
2. **Eager engine creation at startup** — Simpler mental model, but breaks documentation and local exploration without Postgres.
3. **Calling sync sessions from async handlers** — Convenient but can block the event loop; rejected.

## Consequences

- Database-backed handlers should remain sync unless the project deliberately migrates to async SQLAlchemy.
- Tests that need PostgreSQL must provide a disposable database (Compose or CI service).
- Connection pooling, timeouts and readiness checks are configured via environment settings.
- A later move to async would require a coordinated change of engine, session factory, dependencies and route style — not a gradual mix of sync and async sessions.
