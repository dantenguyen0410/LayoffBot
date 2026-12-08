from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4


@dataclass
class RecurringBillRecord:
    id: str
    name: str
    expected_amount: Decimal
    due_day: int
    created_at: datetime
    updated_at: datetime


@dataclass
class BillPaymentRecord:
    bill_id: str
    billing_month: str
    is_paid: bool
    paid_at: datetime | None
    updated_at: datetime


class RecurringBillRepository:
    def __init__(self) -> None:
        self._bills: dict[str, RecurringBillRecord] = {}
        self._payments: dict[tuple[str, str], BillPaymentRecord] = {}

    def create_bill(
        self, name: str, expected_amount: Decimal, due_day: int
    ) -> RecurringBillRecord:
        now = datetime.now(UTC)
        record = RecurringBillRecord(
            id=str(uuid4()),
            name=name,
            expected_amount=expected_amount.quantize(Decimal("0.01")),
            due_day=due_day,
            created_at=now,
            updated_at=now,
        )
        self._bills[record.id] = record
        return record

    def get_bill(self, bill_id: str) -> RecurringBillRecord | None:
        return self._bills.get(bill_id)

    def list_bills(self) -> list[RecurringBillRecord]:
        return sorted(
            self._bills.values(),
            key=lambda b: (b.due_day, b.name.lower()),
        )

    def get_payment(
        self, bill_id: str, billing_month: str
    ) -> BillPaymentRecord | None:
        return self._payments.get((bill_id, billing_month))

    def upsert_payment(
        self, bill_id: str, billing_month: str, is_paid: bool
    ) -> BillPaymentRecord:
        now = datetime.now(UTC)
        payment = BillPaymentRecord(
            bill_id=bill_id,
            billing_month=billing_month,
            is_paid=is_paid,
            paid_at=now if is_paid else None,
            updated_at=now,
        )
        self._payments[(bill_id, billing_month)] = payment
        return payment

    def delete_bill(self, bill_id: str) -> bool:
        if bill_id not in self._bills:
            return False
        del self._bills[bill_id]
        keys_to_remove = [k for k in self._payments if k[0] == bill_id]
        for key in keys_to_remove:
            del self._payments[key]
        return True


recurring_bill_repository = RecurringBillRepository()
