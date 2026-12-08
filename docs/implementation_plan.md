# Implementation Plan (BROWNFIELD)

Brownfield implementation task breakdown for integrating the full Expenses Dashboard (Quick-Add form, Monthly Summary with category breakdown, Category/Month-Year Filter Bar, newest-first Expense List with friendly empty state, and Delete Safeguard) into Expense Tracker Lite while strictly preserving and isolating the existing Monthly Recurring Bills Checklist and Personal Savings Jars modules across backend, frontend, tests, Docker, and documentation.

## Architecture & Execution Notes
- BROWNFIELD PRESERVATION (BRD-003, R1-06): Preserve all existing routes (/api/v1/health, /api/v1/recurring-bills, /api/v1/savings-goals), services, repositories, UI views (RecurringBillsView.tsx, SavingsGoalsView.tsx), and test suites (tests/test_recurring_bills_api.py, tests/test_savings_goals_api.py) without modification to their behavior.
- Zero-Authentication Mode (BRD-001): Intentional deviation from the Golden Stack JWT baseline; users land directly on the Expenses tab with zero login or registration friction.
- Financial Precision (R1-01, R1-05): Enforce strict Python Decimal and PostgreSQL NUMERIC(12, 2) arithmetic with CHECK (amount > 0) and Pydantic v2 HTTP 422 validation on invalid amounts or unsupported categories.
- Layered Modular Monolith: Maintain clean separation across app/schemas, app/repositories, app/services, app/api/v1, and frontend/src/{types,api,components}.

## Ordered Implementation Tasks

| Task ID | Layer | Effort | Title | Mapped Reqs | Target Files | Dependencies |
|---|---|---|---|---|---|---|
| TASK-001 | `test` | M | Author TDD API Tests for Expenses and Isolation | BRD-001, BRD-002, BRD-003, SRS-002, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, UC-001, UC-002, UC-003, R1-01, R1-02, R1-03, R1-04, R1-05, R1-06 | `tests/test_api.py` | - |
| TASK-002 | `schema` | S | Refine Expense Pydantic v2 Schemas and Validation | FRD-001, FRD-004, R1-01, R1-02, R1-05 | `app/schemas/expense.py` | TASK-001 |
| TASK-003 | `repository` | M | Refine Async Expense Repository and Table DDL | SRS-002, FRD-002, FRD-003, FRD-004, FRD-005, R1-03, R1-04, R1-05, R1-06 | `app/core/database.py`, `app/repositories/expense_repository.py` | TASK-002 |
| TASK-004 | `service` | S | Refine Expense Domain Service Logic | BRD-002, BRD-003, FRD-001, FRD-003, FRD-004, FRD-005, R1-05, R1-06 | `app/services/expense_service.py` | TASK-003 |
| TASK-005 | `api` | S | Refine Expenses FastAPI Router and OpenAPI Contracts | BRD-001, BRD-002, BRD-003, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, R1-01, R1-02, R1-03, R1-04, R1-05, R1-06 | `app/api/v1/expenses.py`, `app/api/v1/__init__.py`, `app/main.py` | TASK-004 |
| TASK-006 | `frontend` | L | Integrate Full Expenses Dashboard in React SPA | BRD-001, BRD-002, BRD-003, SRS-001, SRS-002, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, UC-001, UC-002, UC-003, R1-01, R1-02, R1-03, R1-04, R1-05, R1-06 | `frontend/package.json`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/types/expense.ts`, `frontend/src/components/QuickAddForm.tsx`, `frontend/src/components/MonthlySummary.tsx`, `frontend/src/components/FilterBar.tsx`, `frontend/src/components/ExpenseList.tsx`, `frontend/src/components/DeleteSafeguard.tsx` | TASK-005 |
| TASK-007 | `devops` | S | Verify Multi-Service Docker Containerization and Env Config | SRS-002, SRS-003, BRD-003 | `Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.env.example` | TASK-005, TASK-006 |
| TASK-008 | `docs` | S | Update Project README and Architecture Decisions Docs | BRD-001, BRD-002, BRD-003, SRS-003 | `README.md`, `docs/architecture_decisions.md` | TASK-006, TASK-007 |

### TASK-001: Author TDD API Tests for Expenses and Isolation
- **Layer:** `test` | **Effort:** M
- **Description:** Write and expand pytest integration/unit tests in tests/test_api.py following Test-First principles to cover POST /api/v1/expenses, GET /api/v1/expenses (newest-first ordering and category/month/year filtering), GET /api/v1/expenses/summary (exact Decimal monthly total and per-category subtotals), DELETE /api/v1/expenses/{expense_id} (persistent removal), HTTP 422 rejection for amount <= 0 or invalid categories, default today's date, and strict isolation from recurring_bills and savings_goals. Preserve tests/test_recurring_bills_api.py and tests/test_savings_goals_api.py intact.
- **Target Files:** `tests/test_api.py`
- **Acceptance Criteria:** pytest tests/test_api.py covers all R1-01..R1-06 rules and edge cases; existing tests/test_recurring_bills_api.py and tests/test_savings_goals_api.py remain untouched and pass.

### TASK-002: Refine Expense Pydantic v2 Schemas and Validation
- **Layer:** `schema` | **Effort:** S
- **Description:** Verify and update app/schemas/expense.py to define strict Pydantic v2 schemas: ExpenseCategory enum ('Food & Dining', 'Transport', 'Shopping', 'Other'), ExpenseCreate (Decimal amount > 0, category, expense_date defaulting to today, optional note max 255 chars), ExpenseResponse, ExpenseListResponse (items, total_count), ExpenseDeleteResponse (deleted, id), and ExpenseSummaryResponse (month, year, total_amount, by_category). Preserve app/schemas/recurring_bill.py and app/schemas/savings_goal.py.
- **Target Files:** `app/schemas/expense.py`
- **Acceptance Criteria:** Submitting amount <= 0 or an unsupported category raises Pydantic ValidationError (HTTP 422); omitting expense_date defaults to current date; all monetary fields serialize as exact Decimal strings.

### TASK-003: Refine Async Expense Repository and Table DDL
- **Layer:** `repository` | **Effort:** M
- **Description:** Verify and update app/core/database.py and app/repositories/expense_repository.py to ensure the expenses table enforces NUMERIC(12, 2) CHECK (amount > 0), category CHECK constraint, and indexes on (expense_date DESC, created_at DESC) and (category). Implement parameterized async queries for create, list with optional category/month/year filters ordered newest-first, monthly summary aggregation, and delete by UUID. Preserve recurring_bill_repository.py and savings_goal_repository.py.
- **Target Files:** `app/core/database.py`, `app/repositories/expense_repository.py`
- **Acceptance Criteria:** Expenses persist durably in PostgreSQL; queries return newest-first ordering (expense_date DESC, created_at DESC); filtering by category and/or month/year returns exact matches; recurring_bills, bill_payments, and savings_goals tables are never touched.

### TASK-004: Refine Expense Domain Service Logic
- **Layer:** `service` | **Effort:** S
- **Description:** Verify and update app/services/expense_service.py to coordinate expense creation, filtered newest-first listing, persistent deletion (raising 404 when ID not found), and monthly summary calculation using exact Decimal arithmetic ensuring all four categories ('Food & Dining', 'Transport', 'Shopping', 'Other') are present in by_category and their sum equals total_amount. Preserve recurring_bill_service.py and savings_goal_service.py.
- **Target Files:** `app/services/expense_service.py`
- **Acceptance Criteria:** Monthly summary by_category always includes all 4 allowed categories with exact Decimal sums matching total_amount; deleting a non-existent UUID returns a clean 404; no cross-module calls to recurring bills or savings goals.

### TASK-005: Refine Expenses FastAPI Router and OpenAPI Contracts
- **Layer:** `api` | **Effort:** S
- **Description:** Verify and update app/api/v1/expenses.py, app/api/v1/__init__.py, and app/main.py to expose GET /api/v1/expenses, POST /api/v1/expenses, DELETE /api/v1/expenses/{expense_id}, and GET /api/v1/expenses/summary matching the approved HLD OpenAPI 3.1 contracts. Preserve /health, /api/v1/health, /api/v1/recurring-bills, and /api/v1/savings-goals routers.
- **Target Files:** `app/api/v1/expenses.py`, `app/api/v1/__init__.py`, `app/main.py`
- **Acceptance Criteria:** All expense endpoints match HLD request/response schemas and return proper HTTP status codes (200/201/404/422); full pytest suite (test_api.py, test_recurring_bills_api.py, test_savings_goals_api.py) passes 100%.

### TASK-006: Integrate Full Expenses Dashboard in React SPA
- **Layer:** `frontend` | **Effort:** L
- **Description:** Update the React 18 + Vite + TypeScript + TailwindCSS frontend to replace the placeholder Expenses tab in frontend/src/App.tsx with the complete Expenses Dashboard (defaulting initial tab to 'expenses' while preserving 'bills' with live unpaidCount badge and 'savings' tabs). Wire frontend/src/api/client.ts and frontend/src/types/expense.ts with QuickAddForm.tsx (2-3 tap entry, client-side amount > 0 validation, 4 categories, default today's date, optional note), MonthlySummary.tsx (monthly total + 4 category subtotals), FilterBar.tsx (category + month/year filters), ExpenseList.tsx (newest-first with friendly empty state), and DeleteSafeguard.tsx (confirmation/undo before permanent delete). Preserve RecurringBillsView.tsx and SavingsGoalsView.tsx untouched.
- **Target Files:** `frontend/package.json`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/types/expense.ts`, `frontend/src/components/QuickAddForm.tsx`, `frontend/src/components/MonthlySummary.tsx`, `frontend/src/components/FilterBar.tsx`, `frontend/src/components/ExpenseList.tsx`, `frontend/src/components/DeleteSafeguard.tsx`
- **Acceptance Criteria:** npm run build succeeds with zero TypeScript errors; Expenses tab loads by default on mobile (375px) and desktop without overflow; adding/filtering/deleting expenses updates the list and monthly summary immediately and persists across page refresh; Recurring Bills and Savings Jars tabs work unchanged.

### TASK-007: Verify Multi-Service Docker Containerization and Env Config
- **Layer:** `devops` | **Effort:** S
- **Description:** Verify and refine Dockerfile, frontend/Dockerfile, docker-compose.yml, requirements.txt, and .env.example so the PostgreSQL 16 database, FastAPI backend (running as non-root appuser), and Nginx-served React frontend build and start cleanly with healthchecks and /api reverse proxying.
- **Target Files:** `Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.env.example`
- **Acceptance Criteria:** docker-compose up --build starts db (healthy), api (port 8000, /health -> ok), and frontend (port 3000) cleanly with all three modules (Expenses, Recurring Bills, Savings Jars) operational.

### TASK-008: Update Project README and Architecture Decisions Docs
- **Layer:** `docs` | **Effort:** S
- **Description:** Update README.md and docs/architecture_decisions.md to document the integrated Expenses Dashboard, Expenses API endpoints, zero-authentication rationale, Decimal financial precision, and brownfield module isolation guarantees.
- **Target Files:** `README.md`, `docs/architecture_decisions.md`
- **Acceptance Criteria:** README.md and docs/architecture_decisions.md accurately reflect all Expenses, Recurring Bills, and Savings Jars endpoints, setup instructions, and architectural decisions.

## Documentation Updates

### [UPDATE] `README.md`
Document the integrated Expenses Dashboard, Expenses REST API endpoints, and brownfield preservation of Recurring Bills and Savings Jars.

```markdown
# Expense Tracker Lite

A lightweight, zero-authentication personal finance tracker built with **React 18 + TypeScript + Vite + TailwindCSS**, **Python 3.12 + FastAPI + Pydantic v2**, and **PostgreSQL 16**.

## Core Modules
- **Everyday Expenses Dashboard (BRD-001..002, FRD-001..005):** Quick-Add expense form (2-3 taps, strict `amount > 0`, 4 categories, default today's date, optional note), Monthly Spending Summary with per-category breakdown, Category and Month/Year Filter Bar, newest-first Expense List with friendly empty state, and accidental-deletion safeguard.
- **Monthly Recurring Bills Checklist (Preserved):** Track fixed monthly bills, toggle paid/unpaid status per `YYYY-MM` month, and monitor live unpaid counts.
- **Personal Savings Jars (Preserved):** Create savings goals, deposit/withdraw with over-withdrawal protection, and track progress percentages.
- **Complete Module Isolation (BRD-003, R1-06):** Expenses, Recurring Bills, and Savings Jars use dedicated tables, services, repositories, and routers.

## API Endpoints
- `GET /api/v1/health` — Service health check
- `GET /api/v1/expenses?category=&month=&year=` — List expenses newest-first with optional filters
- `POST /api/v1/expenses` — Create an expense (`amount > 0`, allowed category)
- `DELETE /api/v1/expenses/{expense_id}` — Permanently delete an expense
- `GET /api/v1/expenses/summary?month=&year=` — Monthly total and per-category Decimal breakdown
- `GET/POST/PUT/DELETE /api/v1/recurring-bills...` — Preserved Recurring Bills endpoints
- `GET/POST /api/v1/savings-goals...` — Preserved Savings Jars endpoints

## Quick Start (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API & OpenAPI Docs: `http://localhost:8000/docs`
```

### [UPDATE] `docs/architecture_decisions.md`
Record ADRs for brownfield Expenses Dashboard integration, zero-auth intentional deviation, exact Decimal precision, and strict module isolation.

```markdown
# Architecture Decision Records (ADRs)

## ADR-001: Modular Monolith with Brownfield Isolation
- **Decision:** Keep Expenses, Monthly Recurring Bills, and Personal Savings Jars in separate PostgreSQL tables (`expenses`, `recurring_bills`, `bill_payments`, `savings_goals`), repositories, services, FastAPI routers, and React views.
- **Rationale:** Guarantees BRD-003 and R1-06 isolation so mutating expenses never affects recurring bills or savings goals.

## ADR-002: Zero-Authentication Mode
- **Decision:** Omit JWT login/registration flows and land users directly on the Expenses tab.
- **Rationale:** Explicitly required by BRD-001 for frictionless 2-3 tap daily expense entry.

## ADR-003: Exact Decimal Financial Precision
- **Decision:** Use PostgreSQL `NUMERIC(12, 2)` with `CHECK (amount > 0)` and Python `Decimal` via Pydantic v2.
- **Rationale:** Prevents floating-point rounding drift in monthly totals and per-category breakdowns (R1-01, R1-05).
```
