"""Database DDL statements for PostgreSQL 16 isolated modules."""

RECURRING_BILLS_DDL = """
CREATE TABLE IF NOT EXISTS recurring_bills (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(120) NOT NULL CHECK (length(trim(name)) > 0),
    expected_amount NUMERIC(12, 2) NOT NULL CHECK (expected_amount > 0),
    due_day SMALLINT NOT NULL CHECK (due_day BETWEEN 1 AND 31),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

RECURRING_BILL_PAYMENTS_DDL = """
CREATE TABLE IF NOT EXISTS recurring_bill_payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bill_id UUID NOT NULL REFERENCES recurring_bills(id) ON DELETE CASCADE,
    billing_month CHAR(7) NOT NULL
        CHECK (billing_month ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'),
    is_paid BOOLEAN NOT NULL DEFAULT FALSE,
    paid_at TIMESTAMPTZ NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_bill_month UNIQUE (bill_id, billing_month)
);
CREATE INDEX IF NOT EXISTS idx_recurring_bill_payments_month
    ON recurring_bill_payments (billing_month);
"""

SAVINGS_GOALS_DDL = """
CREATE TABLE IF NOT EXISTS savings_goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(120) NOT NULL CHECK (length(trim(name)) > 0),
    target_amount NUMERIC(12, 2) NOT NULL CHECK (target_amount > 0),
    saved_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00 CHECK (saved_amount >= 0),
    target_date DATE NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

ALL_DDL_STATEMENTS: tuple[str, ...] = (
    RECURRING_BILLS_DDL,
    RECURRING_BILL_PAYMENTS_DDL,
    SAVINGS_GOALS_DDL,
)
