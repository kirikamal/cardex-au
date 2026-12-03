# Cardex AU — Local Run and Test Runbook

Step-by-step instructions for running and testing Phase 1 Foundation.

## Prerequisites

Install:

- Python 3.13 (uv can install it for you)
- [uv](https://docs.astral.sh/uv/)
- Docker Engine with Docker Compose v2
- Git
- `curl` (optional, for health checks)

Confirm tooling:

```bash
uv --version
docker compose version
python3 --version   # system Python may be older; uv manages 3.13
```

## 1. Clone / enter the project

```bash
cd /path/to/cardex-au
```

## 2. Create environment file

```bash
cp .env.example .env
```

Defaults match the Compose Postgres service (`cardex` / `cardex` / database `cardex` on port `5432`). Never commit `.env`.

## 3. Install Python dependencies

```bash
uv sync --dev
```

This creates `.venv`, installs runtime and development dependencies from `uv.lock`, and selects Python 3.13 from `.python-version`.

## 4. Start PostgreSQL (recommended for readiness and migrations)

From the project root:

```bash
docker compose up -d db
```

Wait until healthy:

```bash
docker compose ps
```

## 5. Apply database migrations

With `.env` pointing at local Postgres:

```bash
uv run alembic upgrade head
```

Confirm revision:

```bash
uv run alembic current
```

Expected: `20260326_0001 (head)`.

## 6. Run the API locally (without Docker for the app process)

```bash
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

- Interactive docs: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

The app factory and `/docs` do **not** require Postgres. Readiness and migrations do.

## 7. Health checks

Liveness (no database):

```bash
curl -i http://127.0.0.1:8000/health/live
```

Expected: `200` and `{"status":"ok"}`.

Readiness (runs `SELECT 1` with a bounded timeout):

```bash
curl -i http://127.0.0.1:8000/health/ready
```

Expected when Postgres is up: `200` and `{"status":"ok"}`.  
Expected when Postgres is down: `503` and `{"status":"unavailable","detail":"database_unreachable"}`.

## 8. Run the full stack with Docker Compose

Builds the API image, starts Postgres 17, runs migrations, then serves the API:

```bash
docker compose up --build
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

Stop:

```bash
docker compose down
```

Data persists in the `cardex_pgdata` volume. To remove it as well (destructive for local data):

```bash
docker compose down -v
```

## 9. Quality checks

Run from the project root after `uv sync --dev`:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
```

Notes:

- Unit/API tests for liveness, OpenAPI and error handlers do not need Postgres.
- Institution model integration tests skip if Postgres is unreachable, or if migrations have not been applied.
- For a full local integration pass: start `db`, run `alembic upgrade head`, then `pytest`.

Optional coverage:

```bash
uv run pytest --cov=app --cov-report=term-missing
```

## 10. CI expectation

GitHub Actions (`.github/workflows/ci.yml`) runs the same quality gates against a Postgres 17 service, applies Alembic migrations, then runs pytest.

## Common issues

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `/health/ready` → 503 | Postgres not running or wrong `DATABASE_URL` | `docker compose up -d db`; check `.env` |
| Alembic connection errors | DB not ready / bad credentials | Wait for healthcheck; match `.env.example` |
| Tests skip institution cases | No DB or migrations missing | Start Postgres; `uv run alembic upgrade head` |
| Import / type errors after pull | Stale environment | `uv sync --dev` |

## What Phase 1 does *not* include

- CDR ingestion
- `/v1` product or offer endpoints (router scaffold only)
- Authentication, Redis, workers, Terraform/AWS, Next.js frontend
