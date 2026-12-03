# Cardex AU

**Australian credit card product and offer intelligence — built with Python, FastAPI and PostgreSQL.**

Cardex AU is an open-source, API-first platform for discovering, normalising and comparing credit card products and promotional offers from Australian banks and financial institutions. It is designed as a production-oriented engineering portfolio project, with an emphasis on reliable ingestion, data provenance, security, testing and cloud deployment.

> **Project status:** Phase 1 — Foundation implemented. The FastAPI application factory, Pydantic Settings, structured logging, JSON error handlers, sync SQLAlchemy session layer, `institutions` schema via Alembic, liveness/readiness health checks, Docker Compose, automated tests and GitHub Actions CI are in place. Product search, CDR ingestion and promotional offer APIs remain planned and are **not** implemented. This project is not affiliated with Australian banks or the Consumer Data Right (CDR) program.

## Goals

- Collect public credit card product information from participating Australian institutions using **Consumer Data Right (CDR) public product APIs**.
- Normalise rates, fees, eligibility and product features into a consistent data model.
- Expose a documented, versioned REST API for product search and comparison.
- Track source provenance, data freshness and historical changes.
- Eventually enrich product records with verified promotions from permitted official sources.

**Not in scope:** credit applications, accessing customer banking data, credit scoring or personalised financial advice.

## Technology stack

| Area | Technology |
| --- | --- |
| Language | Python 3.13 |
| API | FastAPI, Uvicorn, Pydantic v2 |
| Database | PostgreSQL 17, SQLAlchemy 2 (sync), Alembic, psycopg 3 |
| Dependency management | uv |
| HTTP ingestion (planned) | HTTPX |
| Background processing (planned) | Amazon SQS, EventBridge, ECS workers |
| Frontend (planned) | Next.js, TypeScript |
| Cloud infrastructure (planned) | AWS ECS Fargate, RDS, S3, Terraform |
| Quality | pytest, Ruff, mypy |
| CI/CD | GitHub Actions |

## Architecture

```mermaid
flowchart TD
    CDR[CDR Register and Public Product APIs] --> W[Ingestion Workers - planned]
    BANK[Official Bank Offer Pages] --> W
    SCHED[EventBridge Scheduler - planned] --> Q[SQS - planned]
    Q --> W
    W --> VALID[Validation and Normalisation]
    VALID --> DB[(PostgreSQL)]
    W --> S3[(S3 Source Snapshots - planned)]
    CLIENT[API Consumers] --> API[FastAPI REST API]
    WEB[Next.js Website - planned] --> API
    API --> DB
```

The intended deployment is a **modular monolith** with separately deployable API and worker processes. PostgreSQL is the system of record. Redis is optional, not required for correctness.

## Roadmap

- [x] **Phase 1 — Foundation:** FastAPI app, configuration, PostgreSQL, SQLAlchemy models, Alembic migrations, health checks, Docker Compose, automated tests and CI.
- [ ] **Phase 2 — CDR ingestion:** Institution discovery, paginated product collection, product details, retries and source adapters.
- [ ] **Phase 3 — Data quality:** Normalisation, provenance, immutable versions, change detection, reconciliation and background workers.
- [ ] **Phase 4 — Public API:** Search, filters, comparison, pagination, OpenAPI contracts, API keys and rate limits.
- [ ] **Phase 5 — Promotions and UI:** Verified promotional offers, admin review workflow and Next.js frontend.
- [ ] **Phase 6 — Production:** Terraform, AWS deployment, monitoring, alerts, security hardening and recovery runbooks.

## Implemented endpoints (Phase 1)

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health/live` | Process liveness (no database) |
| GET | `/health/ready` | Readiness via `SELECT 1` (503 if database unreachable) |
| GET | `/docs` | Interactive OpenAPI documentation |
| GET | `/openapi.json` | OpenAPI schema |

The `/v1` router is mounted as an empty scaffold. No institution, card or offer HTTP APIs are implemented yet.

## Planned API

All routes below are **proposed contracts**, not a claim that they are implemented.

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/v1/institutions` | List institutions |
| GET | `/v1/cards` | Search and filter credit cards |
| GET | `/v1/cards/{id}` | Retrieve card details |
| GET | `/v1/cards/compare` | Compare selected cards |
| GET | `/v1/cards/{id}/history` | View historical product changes |
| GET | `/v1/offers` | Search verified promotional offers |
| GET | `/v1/offers/{id}` | Retrieve offer details |
| GET | `/v1/metadata/freshness` | View source freshness |

Example future request:

```http
GET /v1/cards?max_annual_fee=100&sort=purchase_rate&limit=20
```

FastAPI exposes interactive API documentation at `/docs` and an OpenAPI schema at `/openapi.json` when the service is running, unless disabled by deployment configuration.

## Local development

Full step-by-step instructions (prerequisites, `.env`, migrations, Compose, health checks and quality commands) are in **[docs/RUNBOOK.md](docs/RUNBOOK.md)**.

### Quick start

```bash
cp .env.example .env
uv sync --dev
docker compose up -d db
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

```bash
curl http://127.0.0.1:8000/health/live
curl http://127.0.0.1:8000/health/ready
curl http://127.0.0.1:8000/docs
```

Or run API + Postgres together:

```bash
docker compose up --build
```

Keep `.env` out of version control.

### Database session strategy

The foundation uses SQLAlchemy 2's synchronous engine and request-scoped `Session` with the psycopg 3 PostgreSQL driver. Synchronous FastAPI dependencies and route handlers run in FastAPI's thread pool, avoiding blocking database calls on the event loop. The engine is created lazily, so app startup and documentation do not require PostgreSQL. See [docs/decisions/0001-sync-sqlalchemy-session-strategy.md](docs/decisions/0001-sync-sqlalchemy-session-strategy.md).

### Quality checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
```

## Data model

### Implemented (Phase 1)

- `institutions` — `id` (UUID), `slug` (unique), `name`, `created_at` / `updated_at` (`TIMESTAMPTZ`)

### Planned

The broader canonical schema is planned around these entities:

- `institution_brands` — brands under a data holder.
- `credit_cards` and `card_versions` — stable product identity and immutable product snapshots.
- `card_rates`, `card_fees`, `card_eligibility` — typed financial product attributes.
- `offers` and `offer_versions` — promotional offers and historical terms.
- `source_observations` — source URLs, retrieval times and evidence.
- `ingestion_runs`, `ingestion_tasks`, `validation_issues` — operational visibility.
- `api_clients`, `audit_logs`, `outbox_events` — access control and reliable change events.

Store money and percentage values using PostgreSQL `NUMERIC`, timestamps using `TIMESTAMPTZ`, and raw source attributes using `JSONB`. Distinguish unknown values from zero.

## Data sourcing and accuracy

Cardex AU prioritises **official CDR public product APIs**. Promotional campaigns may require additional verification against official institution pages and terms and conditions.

- Do not assume every bank, product or promotional offer is covered.
- Preserve the original source URL and the last verification timestamp.
- Treat upstream data as untrusted input; validate and normalise it before publishing.
- Do not represent an unverified or expired promotion as a current confirmed offer.
- Respect applicable API standards, usage policies, website terms and rate limits.

References: [Consumer Data Right](https://www.cdr.gov.au/) · [Consumer Data Standards](https://consumerdatastandardsaustralia.github.io/standards/)

## Security and reliability principles

- No customer banking credentials or private financial records are required.
- Secrets are supplied through environment variables or AWS Secrets Manager, never committed.
- Public API clients and administrative operators have separate authentication and authorisation models.
- Ingestion destinations are allowlisted to mitigate SSRF.
- Collection jobs are idempotent, retryable and auditable.
- Database migrations are versioned and tested.
- Production deployments use TLS, least-privilege IAM and monitoring.

## Contributing

Contributions and suggestions are welcome as the project develops. Please open an issue to discuss significant changes before submitting a pull request. Run the linting, typing and test commands before opening a PR. See [docs/RUNBOOK.md](docs/RUNBOOK.md) for local setup.

## Disclaimer

Cardex AU is an independent software engineering project for informational and educational purposes. It does **not** provide financial advice, guarantee offer availability or determine credit eligibility. Product terms, rates and promotions can change; always confirm details directly with the issuing institution before making financial decisions.

## License

**License not yet selected.** Add a `LICENSE` file before describing the repository as licensed for reuse. Public visibility on GitHub alone does not grant an open-source license.
