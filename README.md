# Expense Tracker Lite

A lightweight, zero-authentication personal expense tracker built with **React 18 + TypeScript + Vite + TailwindCSS**, **Python 3.12 + FastAPI + Pydantic v2**, and **PostgreSQL 16**.

## Framework Selection Rationale
- **Backend (Python FastAPI + Pydantic v2):** Enforces strict `Decimal` validation (`amount > 0`), provides automatic OpenAPI 3.1 documentation, and cleanly separates Router, Service, and Repository layers.
- **Frontend (React 18 + Vite + TypeScript + TailwindCSS):** Delivers a fast, responsive mobile/desktop SPA with zero-friction load times and type-safe API integration.

## Features
- **Zero-Friction Access (BRD-002):** Open and start tracking immediately with no login or accounts required.
- **Quick-Add Expense Form (R1-01, R1-02):** Log expenses in 2-3 taps with positive amount validation, 4 categories (`Food & Dining`, `Transport`, `Shopping`, `Other`), today's date pre-filled, and optional notes.
- **Real-Time Monthly & Category Summary (R1-05):** Instant monthly total and per-category breakdown.
- **Newest-First List & Filters (R1-03, R1-06):** Filter by category and month/year with friendly empty-state messaging.
- **Accidental Deletion Safeguard (R1-04):** Confirmation modal plus Undo toast.

## Quickstart (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API & OpenAPI Docs: `http://localhost:8000/docs`

## Local Development & Tests
```bash
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```
