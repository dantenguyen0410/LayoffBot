# Expense Tracker Lite

A lightweight, zero-authentication personal finance tracker built with **React 18 + TypeScript + Vite + TailwindCSS**, **Python 3.12 + FastAPI + Pydantic v2**, and **PostgreSQL 16**.

## Framework Selection Rationale
- **Backend (Python FastAPI + Pydantic v2):** Enforces strict `Decimal` validation (`amount > 0`), provides automatic OpenAPI 3.1 documentation, and cleanly separates Router, Service, and Repository layers.
- **Frontend (React 18 + Vite + TypeScript + TailwindCSS):** Delivers a fast, responsive mobile/desktop SPA with zero-friction load times and type-safe API integration.

## New Features
- **Monthly Recurring Bills Checklist (BRD-001, FRD-001..003):** Track fixed monthly bills with expected amount (> 0) and due day (1-31), toggle paid/unpaid status per `YYYY-MM` month, view live unpaid bill counts, and remove obsolete bills.
- **Personal Savings Jars (BRD-002, FRD-004..005):** Create savings goals with target amounts (> 0) and optional target dates, deposit or withdraw funds with over-withdrawal protection, and track remaining amount and progress percentage.
- **Complete Isolation (BRD-003, R1-04):** Recurring bills and savings jars are stored in dedicated tables and never modify existing expense records or monthly expense summaries.

## Additional API Endpoints
- `GET /api/v1/recurring-bills?month=YYYY-MM` — List bills with per-month payment status and `unpaid_count`
- `POST /api/v1/recurring-bills` — Create a recurring bill
- `PUT /api/v1/recurring-bills/{bill_id}/payments/{month}` — Toggle paid/unpaid status for a month
- `DELETE /api/v1/recurring-bills/{bill_id}` — Remove a recurring bill
- `GET /api/v1/savings-goals` — List savings goals with `remaining_amount` and `progress_percentage`
- `POST /api/v1/savings-goals` — Create a savings goal
- `POST /api/v1/savings-goals/{goal_id}/deposit` — Deposit funds
- `POST /api/v1/savings-goals/{goal_id}/withdraw` — Withdraw funds (blocks over-withdrawal)
