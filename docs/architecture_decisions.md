# Architecture Decision Records (ADRs)

## ADR-001: Modular Monolith with FastAPI and React 18 + Vite
- **Status:** Accepted
- **Context:** Expense Tracker Lite requires fast local setup, strict validation, and responsive mobile/desktop UX.
- **Decision:** Use Python 3.12+ FastAPI with strict Router/Service/Repository separation and React 18 + TypeScript + Vite + TailwindCSS.

## ADR-002: Zero-Authentication Access (BRD-002)
- **Status:** Accepted
- **Context:** BRD-002 mandates immediate access without accounts, logins, or passwords.
- **Decision:** Omit authentication gates so users land directly on the expense tracker.

## ADR-003: Exact Monetary Precision (R1-01, R1-05)
- **Status:** Accepted
- **Context:** Monthly and category totals must be exact without floating-point drift.
- **Decision:** Validate and aggregate amounts using Python `Decimal` with two-decimal quantization.

## ADR-004: Accidental Deletion Safeguard (R1-04)
- **Status:** Accepted
- **Context:** Users must be protected from accidental deletions while finalized deletions persist.
- **Decision:** `DELETE /api/v1/expenses/{expense_id}` permanently deletes the record and returns its payload, enabling a frontend confirmation modal plus Undo toast that re-posts the record if undone.
