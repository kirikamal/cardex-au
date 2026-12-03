# AGENTS.md — Cardex AU Engineering Instructions

## 1. Project Identity

**Project:** Cardex AU  
**Purpose:** Australian credit card product and promotional offer intelligence platform  
**Architecture:** API-first modular monolith  
**Language:** Python 3.13  
**Primary framework:** FastAPI  
**Database:** PostgreSQL 17  
**Package manager:** uv

Cardex AU collects, validates, normalises, versions and exposes publicly available credit card product information from Australian financial institutions.

This repository is a production-oriented software engineering portfolio project.

All changes must prioritise:

1. Correctness and data integrity
2. Security and privacy
3. Maintainability and readability
4. Testability
5. Operational reliability
6. Performance
7. Simplicity

Do not sacrifice correctness or security for implementation speed.

---

## 2. Source of Truth

Before implementing changes, inspect the relevant existing code, tests, configuration and documentation.

Use the following precedence:

1. Explicit instructions from the current task
2. This AGENTS.md and applicable nested AGENTS.md files
3. Accepted architecture decision records
4. Existing code contracts and tests
5. README.md and technical specifications

If instructions conflict, identify the conflict and ask for clarification rather than silently choosing an incompatible implementation.

The README describes both implemented and planned functionality. Never assume that planned functionality already exists.

Do not claim that a feature is implemented until it is verified.

---

## 3. Mandatory Engineering Rules

### MUST

- Use Python 3.13.
- Use uv for dependency management.
- Use FastAPI for HTTP endpoints.
- Use Pydantic v2 for request and response validation.
- Use SQLAlchemy 2 with modern typed ORM patterns.
- Use Alembic for database schema migrations.
- Use PostgreSQL 17 as the primary database.
- Use pytest for automated testing.
- Use Ruff for linting and formatting.
- Use mypy for static type checking.
- Use explicit type annotations for public functions and methods.
- Use structured logging.
- Use timezone-aware UTC timestamps.
- Use Decimal for monetary amounts and financial rates.
- Use environment-based configuration.
- Validate all external input.
- Preserve data provenance.
- Follow existing project conventions.
- Add or update tests for behavioural changes.
- Keep changes focused on the requested task.

### MUST NOT

- Introduce another web framework.
- Replace PostgreSQL with SQLite for production behaviour.
- Use floating-point values for money.
- Hardcode secrets, credentials or access tokens.
- Commit `.env` files.
- Disable security controls to make tests pass.
- Introduce unnecessary dependencies.
- Add unrelated refactoring.
- Modify historical applied migrations.
- Silently discard invalid financial data.
- Invent credit card products, rates, fees or promotions.
- Treat unverified offers as confirmed.
- Implement features from future phases without explicit approval.
- Claim tests passed without executing them.
- Commit, push, deploy or run destructive commands without explicit authorisation.

---

## 4. Architecture

Use a modular monolith with clear separation of responsibilities.

Recommended dependency direction:

API Router → Service → Repository → Database

External ingestion follows:

Source Adapter → Validation → Normalisation → Persistence

### API Layer

Responsible for:

- HTTP routing
- Request validation
- Response serialization
- Authentication and authorization
- HTTP status codes
- Dependency injection

API routers must remain thin.

Do not implement business rules or complex database queries directly inside route handlers.

### Service Layer

Responsible for:

- Business rules
- Application workflows
- Domain validation
- Transaction orchestration
- Coordination between repositories

Services must not depend on FastAPI request or response objects.

### Repository Layer

Responsible for:

- Database queries
- Persistence
- Query composition
- Data retrieval

Repositories must not contain HTTP-specific logic.

### Model Layer

Responsible for:

- SQLAlchemy ORM mappings
- Relationships
- Database constraints
- Persistence metadata

Do not expose ORM models directly as public API response contracts.

### Schema Layer

Responsible for:

- Pydantic request models
- Pydantic response models
- Input and output validation

Keep API schemas separate from database models.

### Ingestion Layer

Responsible for:

- Institution discovery
- Public product API access
- Response validation
- Normalisation
- Provenance
- Change detection
- Retryable ingestion workflows

Do not couple ingestion adapters directly to FastAPI routers.

---

## 5. Python Coding Standards

Follow PEP 8, PEP 257 and existing repository conventions.

Use:

- Python 3.13-compatible syntax
- Modern built-in generics
- Explicit return types
- Descriptive names
- Small, cohesive functions
- Dependency injection
- Context managers for resource management
- Domain-specific exceptions
- Standard-library functionality when sufficient

Prefer:

```python
def get_card_ids(institution_id: str) -> list[str]:
    ...
```

Avoid unnecessary abstractions, metaclasses, global mutable state and overly complex inheritance.

Do not introduce a generic framework for functionality that can be implemented clearly with ordinary Python.

### Async Programming

Use async functions for asynchronous I/O operations.

Never call blocking HTTP clients or blocking database operations directly inside asynchronous request handlers.

Use a consistent database session strategy.

Do not mix synchronous and asynchronous SQLAlchemy patterns without an explicit architectural reason.

---

## 6. Dependency Management

uv is the only approved Python dependency manager.

Use:

```bash
uv sync --dev
uv add <package>
uv add --dev <package>
uv lock
```

Do not introduce pip requirements files, Poetry or Pipenv as parallel dependency-management systems.

Commit `uv.lock`.

Before adding a dependency:

1. Check whether the standard library is sufficient.
2. Check whether an existing dependency already provides the functionality.
3. Explain why the new dependency is necessary.
4. Consider security, maintenance and compatibility.
5. Update the lockfile.

Do not upgrade unrelated dependencies during feature work.

---

## 7. Database Standards

PostgreSQL is the system of record.

### Required Types

- Monetary values: NUMERIC
- Interest rates and percentages: NUMERIC
- Timestamps: TIMESTAMPTZ
- Source attributes: JSONB
- Identifiers: UUID or another explicitly documented stable identifier strategy

Use Decimal in Python for NUMERIC financial values.

Never use float for financial calculations.

### Schema Requirements

- Define primary keys.
- Define appropriate foreign keys.
- Define uniqueness constraints.
- Define check constraints where useful.
- Add indexes based on query requirements.
- Define explicit nullability.
- Distinguish unknown values from zero.
- Avoid storing authoritative financial attributes only in JSONB when typed columns are appropriate.

### Migrations

All schema changes require Alembic migrations.

Never use `Base.metadata.create_all()` as a replacement for production migrations.

Review autogenerated migrations before accepting them.

Do not rewrite migrations that have already been applied in shared environments.

Test schema upgrades and, where practical, downgrades.

Potentially destructive migrations require explicit approval.

### Transactions

- Keep transaction boundaries explicit.
- Roll back failed transactions.
- Avoid partial persistence of logically atomic operations.
- Do not hide database errors.
- Design ingestion writes for safe retries.

---

## 8. Financial Data Integrity

Financial accuracy is a critical requirement.

Credit card products may contain:

- Purchase interest rates
- Cash advance rates
- Balance transfer rates
- Promotional rates
- Annual fees
- Foreign transaction fees
- Interest-free periods
- Eligibility requirements
- Rewards information
- Promotional start and end dates

### Mandatory Rules

- Use Decimal for rates, fees and monetary values.
- Preserve the units of source values.
- Do not confuse percentages with decimal fractions.
- Do not assume an absent fee means zero.
- Do not assume missing promotional dates.
- Do not silently round source values.
- Preserve raw source attributes.
- Record retrieval and verification timestamps.
- Preserve the official source URL.
- Track the source institution and product identity.

Normalisation must be deterministic and testable.

If a value cannot be interpreted reliably, preserve the original evidence and record a validation issue rather than inventing a value.

---

## 9. CDR Ingestion Requirements

The preferred data source is an official Australian Consumer Data Right public product API.

Do not access customer banking data.

Do not request banking credentials.

Do not assume every institution supports the same API behaviour.

Each source adapter must account for:

- Institution identity
- Product discovery
- Pagination
- Product details
- Timeouts
- Retryable failures
- Rate limits
- Response validation
- Source provenance
- Data freshness

### HTTP Security

- Use HTTPX for ingestion.
- Configure explicit timeouts.
- Use bounded retries with backoff and jitter.
- Retry only appropriate transient failures.
- Honour Retry-After when applicable.
- Do not retry permanent validation errors indefinitely.
- Never log credentials or sensitive headers.
- Restrict outbound destinations to approved hosts.
- Validate redirects and resolved destinations to mitigate SSRF.
- Respect published API standards and usage policies.

Do not scrape institution websites unless the task explicitly authorises it and the collection method complies with applicable terms and restrictions.

### Idempotency

Reprocessing the same source data must not create duplicate canonical products or duplicate immutable versions.

Use stable source identifiers and database constraints.

Avoid relying solely on application-level duplicate checks.

---

## 10. Versioning and Provenance

Cardex AU must support historical product information.

Design for:

- Stable product identity
- Immutable version records
- Source observations
- Retrieval timestamps
- Content hashes
- Change detection
- Validation issues
- Ingestion run history

A new version should be created only when a meaningful, canonical product change is detected.

Exclude volatile metadata such as retrieval timestamps from semantic content hashes.

Never overwrite historical versions to represent a newer product state.

Use database transactions to coordinate version creation and canonical state updates.

Do not delete historical evidence without an explicit retention policy.

---

## 11. Promotional Offer Rules

Promotional offers require additional verification.

An offer must not be published as current and verified unless there is sufficient official evidence.

Track, where available:

- Issuing institution
- Associated credit card
- Official source URL
- Promotional terms
- Eligibility conditions
- Effective dates
- Expiry dates
- Verification timestamp
- Verification status

An expired, unverified or ambiguous offer must not be represented as a currently confirmed promotion.

Keep promotional offer information separate from stable credit card product attributes.

---

## 12. REST API Standards

Use versioned routes under `/v1`.

Use consistent:

- HTTP status codes
- Request validation
- Response schemas
- Pagination
- Filtering
- Sorting
- Error responses
- OpenAPI documentation

### API Rules

- Use plural resource names.
- Validate query parameters.
- Apply bounded pagination.
- Use deterministic sorting.
- Whitelist sortable fields.
- Avoid leaking internal exceptions.
- Avoid exposing database implementation details.
- Keep response contracts backward-compatible where practical.

For paginated endpoints, define a consistent response structure.

Do not return unbounded result sets.

Use explicit response models.

Health endpoints must remain lightweight.

`/health/live` should report process liveness without depending on the database.

`/health/ready` should verify critical readiness dependencies with bounded timeouts.

Do not require authentication for ordinary infrastructure health checks unless the deployment architecture explicitly requires it.

---

## 13. Security Standards

Apply secure-by-default design.

### Secrets

- Use environment variables locally.
- Use AWS Secrets Manager for production secrets when deployed.
- Never commit secrets.
- Never log secrets.
- Never include real credentials in fixtures.
- Never expose stack traces to public API clients.

### Authentication

Keep public API authentication separate from administrative authentication.

Do not introduce administrative endpoints without appropriate authentication and authorisation.

Store API credentials securely.

Do not store plaintext API keys.

### Input Validation

Validate:

- Path parameters
- Query parameters
- Request bodies
- External API responses
- Source URLs
- Pagination parameters
- Filter values

Use parameterised SQL through SQLAlchemy.

Do not construct SQL from untrusted string interpolation.

### External Data

Treat all remote data as untrusted.

Do not follow arbitrary user-supplied URLs.

Do not execute remote content.

Do not allow untrusted source data to control internal application configuration.

---

## 14. Logging and Observability

Use structured application logging.

Include useful contextual fields where available:

- Request ID
- Correlation ID
- Institution ID
- Product ID
- Ingestion run ID
- Operation name
- Duration
- Outcome

Never log secrets or sensitive credentials.

Use appropriate logging levels.

Do not swallow exceptions silently.

Unexpected failures must produce actionable diagnostic information without exposing sensitive implementation details to API clients.

Plan for OpenTelemetry-compatible instrumentation without requiring it in Phase 1.

---

## 15. Testing Requirements

All behavioural changes require automated tests.

Use pytest.

### Test Categories

**Unit tests**
- Domain validation
- Normalisation
- Business rules
- Financial calculations
- Service behaviour

**API tests**
- Request validation
- Response schemas
- HTTP status codes
- Pagination
- Filtering
- Error handling

**Database tests**
- Constraints
- Transactions
- Relationships
- Migrations
- Idempotency

**Ingestion tests**
- Pagination
- Timeouts
- Retry handling
- Malformed responses
- Rate limiting
- Duplicate data
- Source provenance

### Testing Rules

- Tests must be deterministic.
- Do not depend on live bank APIs in ordinary CI.
- Mock external HTTP calls.
- Use realistic, sanitised fixtures.
- Cover success and failure paths.
- Test boundary conditions.
- Avoid arbitrary sleeps.
- Avoid tests dependent on execution order.
- Use PostgreSQL for database integration tests where PostgreSQL-specific behaviour matters.

Do not weaken or remove tests merely to make the test suite pass.

Fix the underlying defect.

---

## 16. Quality Gates

Before declaring a task complete, run the applicable checks:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
```

For database changes, also verify Alembic migrations against a disposable test database.

If a command fails:

1. Investigate the failure.
2. Fix failures caused by the change.
3. Rerun the relevant checks.
4. Report any remaining failures.

If checks cannot run, explain exactly why.

Never report a successful validation that was not performed.

Do not automatically disable linting, typing or tests to bypass failures.

---

## 17. Configuration and Environments

Use Pydantic Settings for application configuration.

Provide safe development defaults where appropriate.

Document required environment variables in `.env.example`.

Never include real secrets in `.env.example`.

Support clear separation between:

- Local development
- Automated testing
- Production

Production settings must not silently fall back to insecure development credentials.

Use explicit database connection configuration.

Avoid environment-dependent behaviour hidden inside business logic.

---

## 18. Docker and Deployment

Docker images must be reproducible and production-oriented.

Requirements:

- Use supported Python base images.
- Prefer multi-stage builds when beneficial.
- Run application processes as a non-root user.
- Avoid unnecessary build tools in runtime images.
- Do not bake secrets into images.
- Use explicit health checks where appropriate.
- Keep images reasonably small.
- Use `.dockerignore`.
- Pin dependencies through the uv lockfile.

Docker Compose is for local development.

Production deployment is planned for AWS ECS Fargate.

Do not introduce Kubernetes, Redis, Celery or additional infrastructure without explicit approval.

---

## 19. AWS Architecture Constraints

Planned infrastructure includes:

- ECS Fargate for API and workers
- RDS PostgreSQL
- S3 for source snapshots
- SQS for ingestion messages
- EventBridge Scheduler
- CloudWatch
- Secrets Manager
- Terraform

These components are planned, not necessarily implemented.

Use least-privilege IAM.

Use private networking for databases.

Encrypt data in transit and at rest.

Do not provision paid cloud infrastructure without explicit authorisation.

Do not deploy infrastructure as a side effect of ordinary code generation.

Do not store Terraform state or cloud credentials in Git.

---

## 20. Documentation Standards

Update documentation whenever behaviour, configuration, contracts or architecture changes.

Maintain:

- README.md
- API documentation
- Environment configuration examples
- Architecture decision records
- Database migration notes where needed

For significant architectural decisions, create an ADR under:

`docs/decisions/`

An ADR should document:

- Context
- Decision
- Alternatives
- Consequences

Keep implemented functionality clearly separated from planned functionality.

Do not describe a proposed endpoint as available until it is implemented and tested.

---

## 21. Phase Boundaries

Implement only the currently authorised project phase.

### Phase 1 — Foundation

Allowed:

- Application scaffold
- Configuration
- PostgreSQL connectivity
- SQLAlchemy models
- Alembic migrations
- Health endpoints
- Docker Compose
- Automated tests
- Linting and typing
- GitHub Actions

### Phase 2 — CDR Ingestion

Allowed after approval:

- Institution discovery
- CDR product collection
- Source adapters
- Pagination
- Retry handling
- HTTP ingestion tests

### Phase 3 — Data Quality

Allowed after approval:

- Normalisation
- Provenance
- Immutable versioning
- Change detection
- Reconciliation
- Background workers

### Phase 4 — Public API

Allowed after approval:

- Search
- Filtering
- Comparison
- Pagination
- API keys
- Rate limiting

### Phase 5 — Promotions and UI

Allowed after approval:

- Promotional offer verification
- Admin review workflows
- Next.js frontend

### Phase 6 — Production

Allowed after approval:

- Terraform
- AWS deployment
- Monitoring
- Alerts
- Operational runbooks

Do not expand the scope into later phases without explicit permission.

Foundational schema design may anticipate later phases, but must not create unnecessary implementation complexity.

---

## 22. Codex Task Execution Workflow

For every non-trivial development task, follow this workflow.

### Step 1 — Understand

- Read the request.
- Inspect relevant code.
- Identify existing patterns.
- Identify dependencies and constraints.
- Confirm the current implementation phase.

### Step 2 — Plan

Before making significant changes, provide:

- Task summary
- Files likely to change
- Proposed approach
- Risks
- Testing strategy

For small, obvious changes, a brief plan is sufficient.

### Step 3 — Implement

- Make focused changes.
- Follow architectural boundaries.
- Preserve existing behaviour unless changes are requested.
- Avoid unrelated modifications.
- Add appropriate tests.
- Update documentation when needed.

### Step 4 — Validate

Run relevant:

- Formatting checks
- Lint checks
- Type checks
- Tests
- Migration checks

Inspect the final diff for unintended changes.

### Step 5 — Report

At completion, provide:

1. Summary of changes
2. Files created or modified
3. Tests and checks executed
4. Results of validation
5. Remaining risks or limitations
6. Suggested next step

Do not claim completion if essential acceptance criteria remain unmet.

---

## 23. Change Safety

Never execute the following without explicit user approval:

- Production database migrations
- Database resets
- Destructive data cleanup
- Production deployments
- AWS infrastructure provisioning
- Secret rotation
- Git force pushes
- Deleting significant project files
- Large dependency upgrades
- Changes to authentication or security policies
- Destructive Git operations

Do not overwrite unrelated uncommitted changes.

Inspect repository status before potentially destructive operations.

Prefer reversible changes.

---

## 24. Performance Principles

Optimise based on evidence.

- Avoid N+1 database queries.
- Use pagination for collections.
- Add indexes for demonstrated access patterns.
- Avoid unnecessary database round trips.
- Use connection pooling appropriately.
- Apply bounded timeouts.
- Use batch operations when appropriate.
- Avoid loading entire large datasets into memory.

Do not add caching or distributed infrastructure without a demonstrated requirement.

Correctness comes before premature optimisation.

---

## 25. Definition of Done

A task is complete only when:

- The requested behaviour is implemented.
- The implementation follows the architecture.
- Appropriate tests are added or updated.
- Relevant tests pass.
- Formatting and linting pass.
- Type checking passes, or existing unrelated failures are clearly documented.
- Database migrations are included when necessary.
- Security implications have been considered.
- Documentation is updated when required.
- No secrets or unintended files are introduced.
- The final diff has been reviewed.
- Remaining limitations are clearly communicated.

If any criterion cannot be satisfied, report it explicitly.

---

## 26. Guiding Principle

Build Cardex AU as a reliable, secure, maintainable and professionally engineered system.

Prefer straightforward, well-tested implementations over unnecessary complexity.

Do not optimise for generating the maximum amount of code.

Optimise for correctness, clarity, maintainability and long-term reliability.