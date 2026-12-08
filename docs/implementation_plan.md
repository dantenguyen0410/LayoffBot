# Implementation Plan (GREENFIELD)

Dependency-ordered implementation plan and documentation updates for Expense Tracker Lite, a greenfield zero-authentication Modular Monolith built with FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16, React 18 + TypeScript + Vite + TailwindCSS, TDD pytest suite, and multi-service Docker Compose.

## Architecture & Execution Notes
- Zero-Authentication Alignment (BRD-002): Authentication gates are intentionally omitted so users land directly on the expense tracker without login or registration.
- Monetary Precision (R1-01, R1-05): Amounts use PostgreSQL NUMERIC(12, 2) with CHECK (amount > 0) and Python Decimal in Pydantic v2 to prevent floating-point rounding errors.
- Strict Layering: Backend separates FastAPI routers, service business logic, and async SQLAlchemy 2.0 repositories, with all endpoints prefixed under /api/v1.
- Delete Safeguard (R1-04): DELETE /api/v1/expenses/{expense_id} returns the deleted record payload so the frontend can combine a confirmation modal with an Undo toast that re-creates the record if undone.

## Ordered Implementation Tasks

| Task ID | Layer | Effort | Title | Mapped Reqs | Target Files | Dependencies |
|---|---|---|---|---|---|---|
| TASK-001 | `core` | S | Initialize backend core config, async DB, and Alembic | SRS-002, SRS-003, BRD-002 | `backend/app/__init__.py`, `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/core/logging.py`, `backend/alembic.ini`, `backend/alembic/env.py` | - |
| TASK-002 | `schema` | M | Define Expense ORM model, Alembic migration, and Pydantic schemas | FRD-001, FRD-002, FRD-003, FRD-004, R1-01, R1-02 | `backend/app/models/__init__.py`, `backend/app/models/expense.py`, `backend/app/schemas/__init__.py`, `backend/app/schemas/expense.py`, `backend/alembic/versions/0001_create_expenses_table.py` | TASK-001 |
| TASK-003 | `test` | M | Author TDD pytest unit and API integration tests | R1-01, R1-02, R1-03, R1-04, R1-05, R1-06, UC-001, UC-002, UC-003 | `backend/tests/conftest.py`, `backend/tests/test_expense_service.py`, `backend/tests/test_expenses_api.py` | TASK-002 |
| TASK-004 | `repository` | M | Implement async ExpenseRepository data access layer | SRS-002, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, R1-03, R1-04, R1-05 | `backend/app/repositories/__init__.py`, `backend/app/repositories/expense_repository.py` | TASK-002 |
| TASK-005 | `service` | M | Implement ExpenseService business logic layer | BRD-001, BRD-003, FRD-001, FRD-003, FRD-004, R1-01, R1-02, R1-04, R1-05 | `backend/app/services/__init__.py`, `backend/app/services/expense_service.py` | TASK-004 |
| TASK-006 | `api` | M | Implement FastAPI /api/v1 routers and application entrypoint | BRD-002, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, UC-001, UC-002, UC-003 | `backend/app/main.py`, `backend/app/api/__init__.py`, `backend/app/api/v1/__init__.py`, `backend/app/api/v1/health.py`, `backend/app/api/v1/expenses.py` | TASK-003, TASK-005 |
| TASK-007 | `frontend` | L | Build React 18 + TypeScript + Vite + TailwindCSS SPA | BRD-001, BRD-002, BRD-003, SRS-001, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, FRD-006, UC-001, UC-002, UC-003, R1-01, R1-02, R1-03, R1-04, R1-05, R1-06 | `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/tailwind.config.js`, `frontend/index.html`, `frontend/src/main.tsx`, `frontend/src/index.css`, `frontend/src/types/expense.ts`, `frontend/src/api/client.ts`, `frontend/src/components/QuickAddForm.tsx`, `frontend/src/components/MonthlySummary.tsx`, `frontend/src/components/FilterBar.tsx`, `frontend/src/components/ExpenseList.tsx`, `frontend/src/components/DeleteSafeguard.tsx`, `frontend/src/App.tsx` | TASK-006 |
| TASK-008 | `devops` | M | Configure multi-service Dockerization and local environment | SRS-002, SRS-003 | `Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker-compose.yml`, `requirements.txt`, `.env.example` | TASK-006, TASK-007 |

### TASK-001: Initialize backend core config, async DB, and Alembic
- **Layer:** `core` | **Effort:** S
- **Description:** Set up the FastAPI backend core package with Pydantic Settings configuration (DATABASE_URL, CORS_ORIGINS, LOG_LEVEL), async SQLAlchemy 2.0 engine and session factory, structured JSON logging, and Alembic migration environment.
- **Target Files:** `backend/app/__init__.py`, `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/core/logging.py`, `backend/alembic.ini`, `backend/alembic/env.py`
- **Acceptance Criteria:** Async SQLAlchemy engine connects to PostgreSQL 16 via DATABASE_URL, get_db dependency yields AsyncSession cleanly, and Alembic env.py imports Base metadata for migrations.

### TASK-002: Define Expense ORM model, Alembic migration, and Pydantic schemas
- **Layer:** `schema` | **Effort:** M
- **Description:** Create the SQLAlchemy Expense model matching the approved DDL (UUID PK, NUMERIC(12,2) amount > 0, category CHECK constraint, expense_date default CURRENT_DATE, note, created_at, and composite indexes), author the initial Alembic migration, and define Pydantic v2 schemas for create, list, delete, health, and monthly summary payloads.
- **Target Files:** `backend/app/models/__init__.py`, `backend/app/models/expense.py`, `backend/app/schemas/__init__.py`, `backend/app/schemas/expense.py`, `backend/alembic/versions/0001_create_expenses_table.py`
- **Acceptance Criteria:** Pydantic ExpenseCreate rejects amount <= 0 and invalid categories, defaults note to empty string and expense_date to today; Alembic upgrade head creates the expenses table with CHECK constraints and both composite indexes.

### TASK-003: Author TDD pytest unit and API integration tests
- **Layer:** `test` | **Effort:** M
- **Description:** Write test-first pytest unit and async API integration tests covering positive amount validation (R1-01), default date and supported categories with optional note (R1-02), newest-first ordering (R1-03), permanent deletion returning deleted payload (R1-04), real-time monthly and category total accuracy (R1-05), and empty-result filtering (R1-06).
- **Target Files:** `backend/tests/conftest.py`, `backend/tests/test_expense_service.py`, `backend/tests/test_expenses_api.py`
- **Acceptance Criteria:** Pytest suite defines isolated async test fixtures and assertions for all /api/v1 endpoints and business rules R1-01 through R1-06, ready to pass once repository, service, and router layers are implemented.

### TASK-004: Implement async ExpenseRepository data access layer
- **Layer:** `repository` | **Effort:** M
- **Description:** Implement ExpenseRepository using SQLAlchemy 2.0 async queries for inserting expenses, listing with optional year/month/category filters ordered by (expense_date DESC, created_at DESC), deleting by UUID while returning the deleted row, and aggregating monthly totals and per-category subtotals.
- **Target Files:** `backend/app/repositories/__init__.py`, `backend/app/repositories/expense_repository.py`
- **Acceptance Criteria:** Repository methods persist and query expenses asynchronously, enforce newest-first ordering, filter accurately by year, month, and category, and return exact Decimal sums per category.

### TASK-005: Implement ExpenseService business logic layer
- **Layer:** `service` | **Effort:** M
- **Description:** Build ExpenseService to orchestrate repository calls, enforce positive Decimal validation, apply default local today's date when omitted, handle 404 not-found errors on deletion, and normalize category_totals so all four categories (Food & Dining, Transport, Shopping, Other) always appear with exact two-decimal totals and counts.
- **Target Files:** `backend/app/services/__init__.py`, `backend/app/services/expense_service.py`
- **Acceptance Criteria:** All unit tests in test_expense_service.py pass, ensuring exact Decimal arithmetic, complete 4-category summary breakdown even when a category has zero spend, and clean domain error handling.

### TASK-006: Implement FastAPI /api/v1 routers and application entrypoint
- **Layer:** `api` | **Effort:** M
- **Description:** Create the FastAPI application with CORS middleware, request logging middleware, OpenAPI 3.1 metadata, and /api/v1 routers for GET /api/v1/health, GET /api/v1/expenses, POST /api/v1/expenses, DELETE /api/v1/expenses/{expense_id}, and GET /api/v1/expenses/summary.
- **Target Files:** `backend/app/main.py`, `backend/app/api/__init__.py`, `backend/app/api/v1/__init__.py`, `backend/app/api/v1/health.py`, `backend/app/api/v1/expenses.py`
- **Acceptance Criteria:** All pytest unit and API integration tests pass, OpenAPI schema is served at /openapi.json, and all /api/v1 endpoints match the HLD contracts with zero authentication gates.

### TASK-007: Build React 18 + TypeScript + Vite + TailwindCSS SPA
- **Layer:** `frontend` | **Effort:** L
- **Description:** Scaffold and implement the responsive Expense Tracker Lite frontend with typed API client, SCR-001 (2-to-3-tap Quick-Add Form defaulting date to today, amount > 0 validation, 4 categories, optional note; Category and Month/Year Filter Bar; Newest-First Expense List with Friendly Empty State), SCR-002 (Monthly Total KPI & interactive Category Breakdown cards), and SCR-003 (Delete Confirmation Modal and Undo Toast).
- **Target Files:** `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/tailwind.config.js`, `frontend/index.html`, `frontend/src/main.tsx`, `frontend/src/index.css`, `frontend/src/types/expense.ts`, `frontend/src/api/client.ts`, `frontend/src/components/QuickAddForm.tsx`, `frontend/src/components/MonthlySummary.tsx`, `frontend/src/components/FilterBar.tsx`, `frontend/src/components/ExpenseList.tsx`, `frontend/src/components/DeleteSafeguard.tsx`, `frontend/src/App.tsx`
- **Acceptance Criteria:** TypeScript compiles cleanly and Vite builds without errors; UI renders cleanly on mobile and desktop viewports with zero auth, real-time summary updates on add/delete, working category and month/year filters, friendly empty state, and delete confirmation plus undo toast.

### TASK-008: Configure multi-service Dockerization and local environment
- **Layer:** `devops` | **Effort:** M
- **Description:** Create backend Dockerfile (running Alembic migrations and Uvicorn), frontend multi-stage Dockerfile (Vite build + Nginx with /api/v1 reverse proxy), docker-compose.yml orchestrating PostgreSQL 16, FastAPI backend, and React frontend with healthchecks, plus requirements.txt and .env.example.
- **Target Files:** `Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker-compose.yml`, `requirements.txt`, `.env.example`
- **Acceptance Criteria:** Running docker compose up --build starts PostgreSQL 16, applies Alembic migrations, serves FastAPI at /api/v1/health, and serves the React SPA with persistent data across container restarts.

## Documentation Updates

### [CREATE] `README.md`
Project overview, architecture summary, quickstart instructions with Docker Compose and local dev setup, API endpoint reference, and test execution commands.

```markdown
# Expense Tracker Lite

A lightweight, zero-authentication personal expense tracker built with **React 18 + TypeScript + Vite + TailwindCSS**, **FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async)**, and **PostgreSQL 16**.

## Features
- **Zero-Friction Access:** Open and start tracking immediately—no login or accounts required.
- **Quick-Add Expense Form:** Log expenses in 2–3 taps with positive amount validation, 4 categories (`Food & Dining`, `Transport`, `Shopping`, `Other`), today's date pre-filled, and optional notes.
- **Real-Time Monthly & Category Summary:** Instant monthly total and per-category breakdown.
- **Newest-First List & Filters:** Filter by category and month/year with friendly empty-state messaging.
- **Accidental Deletion Safeguard:** Confirmation modal plus Undo toast with durable PostgreSQL persistence.

## Quickstart (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API & OpenAPI Docs: `http://localhost:8000/docs`

## Running Tests
```bash
pytest backend/tests
```
```

### [CREATE] `docs/architecture_decisions.md`
Architecture Decision Records documenting the Modular Monolith stack, intentional omission of authentication per BRD-002, Decimal/NUMERIC monetary precision, and delete-with-undo workflow.

```markdown
# Architecture Decision Records (ADRs)

## ADR-001: Modular Monolith with FastAPI, SQLAlchemy 2.0 Async, and React 18 + Vite
- **Status:** Accepted
- **Context:** Expense Tracker Lite requires fast local setup, strict validation, and responsive mobile/desktop UX.
- **Decision:** Use Python 3.12+ FastAPI with strict Router/Service/Repository separation, PostgreSQL 16 via async SQLAlchemy 2.0 + Alembic, and React 18 + TypeScript + Vite + TailwindCSS.

## ADR-002: Zero-Authentication Access (BRD-002)
- **Status:** Accepted
- **Context:** BRD-002 mandates immediate access without accounts, logins, or passwords.
- **Decision:** Omit JWT authentication gates so users land directly on the expense tracker.

## ADR-003: Exact Monetary Precision (R1-01, R1-05)
- **Status:** Accepted
- **Context:** Monthly and category totals must be exact without floating-point drift.
- **Decision:** Store amounts as PostgreSQL `NUMERIC(12, 2)` with `CHECK (amount > 0)` and validate with Python `Decimal` in Pydantic v2.

## ADR-004: Accidental Deletion Safeguard (R1-04)
- **Status:** Accepted
- **Context:** Users must be protected from accidental deletions while finalized deletions persist across reloads.
- **Decision:** `DELETE /api/v1/expenses/{expense_id}` permanently deletes the record and returns its payload, enabling a frontend confirmation modal plus Undo toast that re-posts the record if undone.
```
