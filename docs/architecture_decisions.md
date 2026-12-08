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

## ADR-004: Hardened Non-Root Containerization
- **Decision:** Run the FastAPI backend in a `python:3.12-slim` image as non-root `appuser` exposing port `8000`, orchestrated alongside `postgres:16-alpine` (with healthcheck) and the Nginx-served React frontend via `docker-compose.yml`.
- **Rationale:** Follows least-privilege container security while ensuring reproducible local and production deployments.
