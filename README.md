# Expense Tracker Lite

A lightweight, zero-authentication personal finance tracker built with **React 18 + TypeScript + Vite + TailwindCSS**, **Python 3.12 + FastAPI + Pydantic v2**, and **PostgreSQL 16**.

## Framework Selection Rationale
- **Backend (Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.0 Async):** Enforces strict `Decimal` validation (`amount > 0`), generates automatic OpenAPI 3.1 documentation, and maintains clean separation across Router, Service, and Repository layers.
- **Frontend (React 18 + TypeScript + Vite + TailwindCSS):** Delivers a fast, responsive mobile/desktop SPA with zero-friction load times and strict type-safe `/api/v1` integration.
- **Database (PostgreSQL 16):** Provides durable `NUMERIC(12, 2)` financial precision with table-level `CHECK` constraints and strict table isolation across modules.

## Core Modules
- **Everyday Expenses Dashboard (BRD-001..002, FRD-001..005):** Quick-Add expense form (2-3 taps, strict `amount > 0`, 4 categories, default today's date, optional note), Monthly Spending Summary with per-category breakdown, Category and Month/Year Filter Bar, newest-first Expense List with friendly empty state, and accidental-deletion safeguard.
- **Monthly Recurring Bills Checklist (Preserved):** Track fixed monthly bills, toggle paid/unpaid status per `YYYY-MM` month, and monitor live unpaid counts.
- **Personal Savings Jars (Preserved):** Create savings goals, deposit/withdraw with over-withdrawal protection, and track progress percentages.
- **Complete Module Isolation (BRD-003, R1-06):** Expenses, Recurring Bills, and Savings Jars use dedicated tables, services, repositories, and routers.

## API Endpoints
- `GET /health` and `GET /api/v1/health` — Service health checks
- `GET /api/v1/expenses?category=&month=&year=` — List expenses newest-first with optional filters
- `POST /api/v1/expenses` — Create an expense (`amount > 0`, allowed category)
- `DELETE /api/v1/expenses/{expense_id}` — Permanently delete an expense
- `GET /api/v1/expenses/summary?month=&year=` — Monthly total and per-category `Decimal` breakdown
- `GET /api/v1/recurring-bills?month=YYYY-MM` — List recurring bills with payment status and `unpaid_count`
- `POST /api/v1/recurring-bills` — Create a recurring bill
- `PUT /api/v1/recurring-bills/{bill_id}/payments/{month}` — Toggle paid/unpaid status for a month
- `DELETE /api/v1/recurring-bills/{bill_id}` — Remove a recurring bill
- `GET /api/v1/savings-goals` — List savings goals with `remaining_amount` and `progress_percentage`
- `POST /api/v1/savings-goals` — Create a savings goal
- `POST /api/v1/savings-goals/{goal_id}/deposit` — Deposit funds
- `POST /api/v1/savings-goals/{goal_id}/withdraw` — Withdraw funds (blocks over-withdrawal)

## Quick Start (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API & OpenAPI Docs: `http://localhost:8000/docs`

## Local Development & Tests
```bash
# Backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run Backend Tests
pytest

# Frontend
cd frontend
npm install
npm run dev
```
