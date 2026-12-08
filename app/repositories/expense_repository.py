from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from threading import Lock
from uuid import UUID, uuid4

from app.schemas.expense import ExpenseCategory


@dataclass(frozen=True)
class ExpenseRecord:
    id: UUID
    amount: Decimal
    category: ExpenseCategory
    expense_date: date
    note: str
    created_at: datetime
    seq: int


class ExpenseRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, ExpenseRecord] = {}
        self._seq: int = 0
        self._lock = Lock()

    def create(
        self,
        amount: Decimal,
        category: ExpenseCategory,
        expense_date: date,
        note: str,
    ) -> ExpenseRecord:
        with self._lock:
            self._seq += 1
            record = ExpenseRecord(
                id=uuid4(),
                amount=amount.quantize(Decimal("0.01")),
                category=category,
                expense_date=expense_date,
                note=note,
                created_at=datetime.now(UTC),
                seq=self._seq,
            )
            self._items[record.id] = record
            return record

    def list_expenses(
        self,
        year: int | None = None,
        month: int | None = None,
        category: ExpenseCategory | None = None,
    ) -> list[ExpenseRecord]:
        with self._lock:
            records = list(self._items.values())

        if year is not None:
            records = [r for r in records if r.expense_date.year == year]
        if month is not None:
            records = [r for r in records if r.expense_date.month == month]
        if category is not None:
            records = [r for r in records if r.category == category]

        records.sort(
            key=lambda r: (r.expense_date, r.created_at, r.seq),
            reverse=True,
        )
        return records

    def delete(self, expense_id: UUID) -> ExpenseRecord | None:
        with self._lock:
            return self._items.pop(expense_id, None)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()
            self._seq = 0


_repository_instance = ExpenseRepository()


def get_expense_repository() -> ExpenseRepository:
    return _repository_instance
