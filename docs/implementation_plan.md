# Implementation Plan (BROWNFIELD)

Brownfield implementation plan extending Expense Tracker Lite with two isolated, zero-authentication modules: Monthly Recurring Bills Checklist (/api/v1/recurring-bills) and Personal Savings Jars (/api/v1/savings-goals). Preserves existing /api/v1/expenses endpoints, database records, and test suites untouched while adding async PostgreSQL 16 persistence, Pydantic v2 Decimal validation, TDD pytest coverage, React 18 + TypeScript + TailwindCSS UI views, and updated multi-service Docker configuration.

## Architecture & Execution Notes
- Strict Module Isolation (BRD-003, SRS-002, R1-04): Recurring bills and savings goals use dedicated tables (recurring_bills, recurring_bill_payments, savings_goals), routers, services, and repositories with zero foreign keys or shared state with the existing expenses module.
- Zero-Authentication Consistency (SRS-004): Both new features are accessible immediately via top-level SPA navigation without login, matching the existing Expense Tracker Lite UX.
- Financial Precision & Validation (R1-01, R1-02, R1-03): All monetary amounts use Python Decimal in Pydantic v2 schemas and NUMERIC(12, 2) with CHECK constraints in PostgreSQL 16; due days are constrained to integers 1-31.
- Concurrency-Safe Withdrawals (R1-03): Savings goal withdrawals execute atomically with a conditional database update (WHERE saved_amount >= :amount) to guarantee non-negative balances under concurrent requests.
- Per-Month Payment Tracking (R1-06): Monthly bill payment state is keyed by UNIQUE(bill_id, billing_month) in YYYY-MM format, defaulting to unpaid for months without a paid record.

## Ordered Implementation Tasks

| Task ID | Layer | Effort | Title | Mapped Reqs | Target Files | Dependencies |
|---|---|---|---|---|---|---|
| TASK-001 | `core` | M | Add Async PostgreSQL Database Setup and DDL Initialization | SRS-001, SRS-002, R1-01, R1-02, R1-03, R1-04 | `app/core/database.py`, `app/core/config.py`, `app/main.py` | - |
| TASK-002 | `schema` | S | Define Pydantic v2 Schemas for Recurring Bills and Savings Goals | SRS-002, SRS-003, FRD-001, FRD-002, FRD-004, FRD-005, R1-01, R1-02, R1-05 | `app/schemas/recurring_bill.py`, `app/schemas/savings_goal.py`, `app/schemas/__init__.py` | TASK-001 |
| TASK-003 | `test` | M | Author TDD Pytest Suite for Bills, Savings, and Expense Isolation | BRD-003, SRS-001, SRS-002, SRS-003, UC-001, UC-002, UC-003, UC-004, R1-01, R1-02, R1-03, R1-04, R1-05, R1-06 | `tests/test_recurring_bills_api.py`, `tests/test_savings_goals_api.py` | TASK-002 |
| TASK-004 | `repository` | M | Implement Async Repositories for Recurring Bills and Savings Goals | SRS-001, SRS-002, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, R1-03, R1-04, R1-06 | `app/repositories/recurring_bill_repository.py`, `app/repositories/savings_goal_repository.py`, `app/repositories/__init__.py` | TASK-001, TASK-002 |
| TASK-005 | `service` | M | Implement Business Logic Services for Recurring Bills and Savings Goals | BRD-001, BRD-002, SRS-003, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, R1-01, R1-03, R1-05, R1-06 | `app/services/recurring_bill_service.py`, `app/services/savings_goal_service.py`, `app/services/__init__.py` | TASK-004 |
| TASK-006 | `api` | M | Expose FastAPI v1 Routers for Recurring Bills and Savings Goals | BRD-001, BRD-002, BRD-003, SRS-002, SRS-003, FRD-001, FRD-002, FRD-003, FRD-004, FRD-005, UC-001, UC-002, UC-003, UC-004 | `app/api/v1/recurring_bills.py`, `app/api/v1/savings_goals.py`, `app/api/v1/__init__.py`, `app/main.py` | TASK-003, TASK-005 |
| TASK-007 | `frontend` | M | Extend Frontend API Client, Types, and Zero-Auth Navigation Shell | BRD-003, SRS-003, SRS-004, R1-04 | `frontend/package.json`, `frontend/src/types/recurringBill.ts`, `frontend/src/types/savingsGoal.ts`, `frontend/src/api/client.ts`, `frontend/src/App.tsx` | TASK-006 |
| TASK-008 | `frontend` | M | Build Monthly Recurring Bills Checklist UI Components | BRD-001, SRS-001, SRS-003, FRD-001, FRD-002, FRD-003, UC-001, UC-002, R1-01, R1-02, R1-06 | `frontend/src/components/RecurringBillsView.tsx`, `frontend/src/components/RecurringBillForm.tsx`, `frontend/src/components/RecurringBillList.tsx` | TASK-007 |
| TASK-009 | `frontend` | M | Build Personal Savings Jars UI Components | BRD-002, SRS-001, SRS-003, FRD-004, FRD-005, UC-003, UC-004, R1-01, R1-03, R1-05 | `frontend/src/components/SavingsGoalsView.tsx`, `frontend/src/components/SavingsGoalForm.tsx`, `frontend/src/components/SavingsGoalCard.tsx` | TASK-007 |
| TASK-010 | `devops` | S | Update Dependencies, Environment Template, and Multi-Service Docker Setup | SRS-001, SRS-002 | `requirements.txt`, `.env.example`, `Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml` | TASK-006, TASK-008, TASK-009 |

### TASK-001: Add Async PostgreSQL Database Setup and DDL Initialization
- **Layer:** `core` | **Effort:** M
- **Description:** Configure SQLAlchemy 2.0 async engine and session dependency in app/core/database.py using DATABASE_URL from app/core/config.py, and define the isolated PostgreSQL 16 DDL/ORM models for recurring_bills, recurring_bill_payments, and savings_goals with all CHECK and UNIQUE constraints. Wire startup table initialization cleanly in app/main.py without altering existing expenses initialization.
- **Target Files:** `app/core/database.py`, `app/core/config.py`, `app/main.py`
- **Acceptance Criteria:** Async SQLAlchemy engine connects to PostgreSQL 16 via DATABASE_URL; recurring_bills, recurring_bill_payments (with uq_bill_month and idx_recurring_bill_payments_month), and savings_goals tables are created with exact CHECK constraints; existing expenses table and /api/v1/health endpoint remain unaffected.

### TASK-002: Define Pydantic v2 Schemas for Recurring Bills and Savings Goals
- **Layer:** `schema` | **Effort:** S
- **Description:** Create strict Pydantic v2 request and response schemas using Decimal for monetary fields (expected_amount > 0, target_amount > 0, amount > 0), integer bounds (1 <= due_day <= 31), YYYY-MM month regex validation, and computed savings progress fields (remaining_amount, progress_percentage).
- **Target Files:** `app/schemas/recurring_bill.py`, `app/schemas/savings_goal.py`, `app/schemas/__init__.py`
- **Acceptance Criteria:** Pydantic v2 schemas reject non-positive amounts, blank names, invalid YYYY-MM strings, and due_day values outside 1-31 with descriptive validation errors; response schemas serialize Decimal values cleanly as strings matching the OpenAPI contract.

### TASK-003: Author TDD Pytest Suite for Bills, Savings, and Expense Isolation
- **Layer:** `test` | **Effort:** M
- **Description:** Write test-first pytest integration and unit tests covering all recurring bill endpoints (create, list by YYYY-MM, toggle paid/unpaid across independent months, unpaid_count recalculation, delete), all savings goal endpoints (create, list, deposit, valid withdraw, over-withdrawal 400/422 rejection, progress_percentage and remaining_amount calculation), validation edge cases (R1-01, R1-02, R1-03), and an explicit isolation test verifying existing /api/v1/expenses records and totals remain 100% unchanged.
- **Target Files:** `tests/test_recurring_bills_api.py`, `tests/test_savings_goals_api.py`
- **Acceptance Criteria:** Pytest suites cover all positive and negative acceptance criteria for recurring bills, savings goals, and R1-04 expense isolation; tests initially fail prior to service/API implementation and pass 100% alongside untouched tests/test_api.py once implemented.

### TASK-004: Implement Async Repositories for Recurring Bills and Savings Goals
- **Layer:** `repository` | **Effort:** M
- **Description:** Implement isolated SQLAlchemy 2.0 async repository classes for recurring_bills/recurring_bill_payments (CRUD, LEFT JOIN by billing_month, upsert payment status, cascade delete) and savings_goals (create, list, atomic deposit, conditional atomic withdrawal WHERE saved_amount >= :amount to prevent negative balances).
- **Target Files:** `app/repositories/recurring_bill_repository.py`, `app/repositories/savings_goal_repository.py`, `app/repositories/__init__.py`
- **Acceptance Criteria:** Repositories persist and retrieve records exclusively from recurring_bills, recurring_bill_payments, and savings_goals; conditional withdrawal returns None/raises domain error if saved_amount < withdrawal_amount without mutating the row.

### TASK-005: Implement Business Logic Services for Recurring Bills and Savings Goals
- **Layer:** `service` | **Effort:** M
- **Description:** Implement RecurringBillService (defaulting month to current YYYY-MM, computing unpaid_count per month, validating month format and bill existence) and SavingsGoalService (computing remaining_amount = max(0, target - saved) and progress_percentage = min(100, round((saved / target) * 100, 2)), enforcing positive amounts and non-negative balance invariants).
- **Target Files:** `app/services/recurring_bill_service.py`, `app/services/savings_goal_service.py`, `app/services/__init__.py`
- **Acceptance Criteria:** Services accurately compute unpaid_count per month and savings progress metrics (e.g., 250/1000 -> remaining 750, progress 25%; >= target -> remaining 0, progress 100%); over-withdrawal raises a clear domain error translated to HTTP 400/422.

### TASK-006: Expose FastAPI v1 Routers for Recurring Bills and Savings Goals
- **Layer:** `api` | **Effort:** M
- **Description:** Create FastAPI routers for /api/v1/recurring-bills (GET, POST, PUT /{bill_id}/payments/{month}, DELETE /{bill_id}) and /api/v1/savings-goals (GET, POST, POST /{goal_id}/deposit, POST /{goal_id}/withdraw) with structured logging via app/core/logging.py and register them in app/api/v1/__init__.py and app/main.py.
- **Target Files:** `app/api/v1/recurring_bills.py`, `app/api/v1/savings_goals.py`, `app/api/v1/__init__.py`, `app/main.py`
- **Acceptance Criteria:** All 8 new REST endpoints match the approved OpenAPI contract; invalid inputs and over-withdrawals return HTTP 400/422 with clear JSON detail messages; pytest passes all tests in tests/test_api.py, tests/test_recurring_bills_api.py, and tests/test_savings_goals_api.py.

### TASK-007: Extend Frontend API Client, Types, and Zero-Auth Navigation Shell
- **Layer:** `frontend` | **Effort:** M
- **Description:** Add TypeScript interfaces for recurring bills and savings goals, extend frontend/src/api/client.ts with typed async methods and standardized HTTP 400/422 error parsing for /api/v1/recurring-bills and /api/v1/savings-goals, and update frontend/src/App.tsx with a clean, responsive, zero-authentication top navigation bar switching between Expenses, Monthly Bills, and Savings Jars while keeping existing expense components intact.
- **Target Files:** `frontend/package.json`, `frontend/src/types/recurringBill.ts`, `frontend/src/types/savingsGoal.ts`, `frontend/src/api/client.ts`, `frontend/src/App.tsx`
- **Acceptance Criteria:** TypeScript compiles cleanly with zero errors; users can switch between Expenses Overview, Monthly Bills Checklist, and Personal Savings Jars without authentication; existing expense view behavior is completely unchanged.

### TASK-008: Build Monthly Recurring Bills Checklist UI Components
- **Layer:** `frontend` | **Effort:** M
- **Description:** Implement the Recurring Bills UI module with a YYYY-MM month selector (defaulting to current month), live unpaid bill count badge, Add Recurring Bill form with inline validation (name, expected amount > 0, due day 1-31), and bill checklist rows with per-month paid/unpaid toggle checkboxes and remove buttons.
- **Target Files:** `frontend/src/components/RecurringBillsView.tsx`, `frontend/src/components/RecurringBillForm.tsx`, `frontend/src/components/RecurringBillList.tsx`
- **Acceptance Criteria:** Users can add bills, switch months, toggle paid/unpaid status with immediate unpaid count updates, and delete bills; invalid inputs show clear inline alerts; all state persists across browser refresh.

### TASK-009: Build Personal Savings Jars UI Components
- **Layer:** `frontend` | **Effort:** M
- **Description:** Implement the Personal Savings Jars UI module with a Create Savings Goal form (name, target amount > 0, optional target date), savings jar cards displaying saved total, remaining amount, target date, and visual progress percentage bar, and inline deposit/withdraw controls with clear inline error alerts for invalid amounts or over-withdrawals.
- **Target Files:** `frontend/src/components/SavingsGoalsView.tsx`, `frontend/src/components/SavingsGoalForm.tsx`, `frontend/src/components/SavingsGoalCard.tsx`
- **Acceptance Criteria:** Users can create savings goals, deposit funds, and withdraw funds with immediate updates to saved balance, remaining amount, and progress bar; over-withdrawals display a clear error message without altering balance; state persists across refresh.

### TASK-010: Update Dependencies, Environment Template, and Multi-Service Docker Setup
- **Layer:** `devops` | **Effort:** S
- **Description:** Add SQLAlchemy 2.0 (async) and asyncpg to requirements.txt, verify .env.example includes DATABASE_URL and PostgreSQL variables, and verify Dockerfile, frontend/Dockerfile, and docker-compose.yml build and run all three services (db, api, frontend) cleanly with health checks and proxy routing for the new /api/v1 endpoints.
- **Target Files:** `requirements.txt`, `.env.example`, `Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`
- **Acceptance Criteria:** docker-compose build and up start db (PostgreSQL 16), api (FastAPI), and frontend (Nginx + React 18) cleanly; all /api/v1/expenses, /api/v1/recurring-bills, and /api/v1/savings-goals endpoints are reachable and persist data in the pgdata volume.

## Documentation Updates

### [UPDATE] `docs/architecture_decisions.md`
Add ADR-002 documenting the isolated modular monolith extension for Monthly Recurring Bills Checklist and Personal Savings Jars, zero-auth alignment, and concurrency-safe withdrawal invariants.

```markdown
## ADR-002: Isolated Modules for Monthly Recurring Bills and Personal Savings Jars
- **Status:** Accepted
- **Context:** Users requested a Monthly Recurring Bills Checklist and Personal Savings Jars within Expense Tracker Lite without affecting existing day-to-day expense tracking or introducing authentication friction.
- **Decision:** Add two standalone vertical slices (`/api/v1/recurring-bills` and `/api/v1/savings-goals`) backed by dedicated PostgreSQL 16 tables (`recurring_bills`, `recurring_bill_payments`, `savings_goals`) with zero foreign keys or shared repository logic with `expenses`. Enforce `Decimal` / `NUMERIC(12, 2)` precision, `CHECK` constraints (`expected_amount > 0`, `target_amount > 0`, `saved_amount >= 0`, `due_day BETWEEN 1 AND 31`), and atomic conditional SQL updates for withdrawals.
- **Consequences:** Existing expense endpoints and tests remain 100% isolated and unaffected; per-month bill payment status scales cleanly via `UNIQUE(bill_id, billing_month)`.
```

### [UPDATE] `README.md`
Document the new Monthly Recurring Bills Checklist and Personal Savings Jars features, API endpoints, and updated local/Docker setup instructions.

```markdown
## New Features
- **Monthly Recurring Bills Checklist (BRD-001, FRD-001..003):** Track fixed monthly bills with expected amount (> 0) and due day (1-31), toggle paid/unpaid status per `YYYY-MM` month, view live unpaid bill counts, and remove obsolete bills.
- **Personal Savings Jars (BRD-002, FRD-004..005):** Create savings goals with target amounts (> 0) and optional target dates, deposit or withdraw funds with over-withdrawal protection, and track remaining amount and progress percentage.
- **Complete Isolation (BRD-003, R1-04):** Recurring bills and savings jars are stored in dedicated PostgreSQL tables and never modify existing expense records or monthly expense summaries.

## Additional API Endpoints
- `GET /api/v1/recurring-bills?month=YYYY-MM` — List bills with per-month payment status and `unpaid_count`
- `POST /api/v1/recurring-bills` — Create a recurring bill
- `PUT /api/v1/recurring-bills/{bill_id}/payments/{month}` — Toggle paid/unpaid status for a month
- `DELETE /api/v1/recurring-bills/{bill_id}` — Remove a recurring bill
- `GET /api/v1/savings-goals` — List savings goals with `remaining_amount` and `progress_percentage`
- `POST /api/v1/savings-goals` — Create a savings goal
- `POST /api/v1/savings-goals/{goal_id}/deposit` — Deposit funds
- `POST /api/v1/savings-goals/{goal_id}/withdraw` — Withdraw funds (blocks over-withdrawal)
```
