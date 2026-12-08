## ADR-002: Isolated Modules for Monthly Recurring Bills and Personal Savings Jars
- **Status:** Accepted
- **Context:** Users requested a Monthly Recurring Bills Checklist and Personal Savings Jars within Expense Tracker Lite without affecting existing day-to-day expense tracking or introducing authentication friction.
- **Decision:** Add two standalone vertical slices (`/api/v1/recurring-bills` and `/api/v1/savings-goals`) backed by dedicated PostgreSQL 16 tables (`recurring_bills`, `recurring_bill_payments`, `savings_goals`) with zero foreign keys or shared repository logic with `expenses`. Enforce `Decimal` / `NUMERIC(12, 2)` precision, `CHECK` constraints (`expected_amount > 0`, `target_amount > 0`, `saved_amount >= 0`, `due_day BETWEEN 1 AND 31`), and atomic conditional updates for withdrawals.
- **Consequences:** Existing expense endpoints and tests remain 100% isolated and unaffected; per-month bill payment status scales cleanly via `UNIQUE(bill_id, billing_month)`.
