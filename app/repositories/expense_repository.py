from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4


@dataclass
class ExpenseRecord:
    id: str
    amount: Decimal
    category: str
    expense_date: date
    note: str | None
    created_at: datetime


class ExpenseRepository:
    def __init__(self) -> None:
        self._items: dict[str, ExpenseRecord] = {}

    def list_all(self) -> list[ExpenseRecord]:
        return sorted(
            self._items.values(),
            key=lambda item: (item.expense_date, item.created_at),
            reverse=True,
        )

    def create(
        self,
        amount: Decimal,
        category: str,
        expense_date: date,
        note: str | None,
    ) -> ExpenseRecord:
        record = ExpenseRecord(
            id=str(uuid4()),
            amount=amount.quantize(Decimal("0.01")),
            category=category,
            expense_date=expense_date,
            note=note,
            created_at=datetime.now(UTC),
        )
        self._items[record.id] = record
        return record

    def delete(self, expense_id: str) -> bool:
        return self._items.pop(expense_id, None) is not None


expense_repository = ExpenseRepository()
