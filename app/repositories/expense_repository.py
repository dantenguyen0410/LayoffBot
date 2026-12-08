from datetime import UTC, datetime
from uuid import uuid4

from app.schemas.expense import ExpenseCategory, ExpenseCreate, ExpenseResponse


class ExpenseRepository:
    def __init__(self) -> None:
        self._expenses: dict[str, ExpenseResponse] = {}

    def create(self, payload: ExpenseCreate) -> ExpenseResponse:
        expense = ExpenseResponse(
            id=str(uuid4()),
            amount=payload.amount,
            category=payload.category,
            expense_date=payload.expense_date,
            note=payload.note,
            created_at=datetime.now(UTC),
        )
        self._expenses[expense.id] = expense
        return expense

    def list(
        self,
        category: ExpenseCategory | None = None,
        month: int | None = None,
        year: int | None = None,
    ) -> list[ExpenseResponse]:
        items = list(self._expenses.values())
        if category is not None:
            items = [item for item in items if item.category == category]
        if month is not None:
            items = [item for item in items if item.expense_date.month == month]
        if year is not None:
            items = [item for item in items if item.expense_date.year == year]
        items.sort(
            key=lambda item: (item.expense_date, item.created_at),
            reverse=True,
        )
        return items

    def delete(self, expense_id: str) -> ExpenseResponse | None:
        return self._expenses.pop(expense_id, None)

    def clear(self) -> None:
        self._expenses.clear()


expense_repository = ExpenseRepository()
