from decimal import Decimal

from app.repositories.expense_repository import ExpenseRepository, expense_repository
from app.schemas.expense import ExpenseCreate, ExpenseListResponse, ExpenseResponse


class ExpenseService:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repo = repository

    def list_expenses(self) -> ExpenseListResponse:
        records = self._repo.list_all()
        total = sum((r.amount for r in records), Decimal("0.00")).quantize(
            Decimal("0.01")
        )
        items = [
            ExpenseResponse(
                id=r.id,
                amount=f"{r.amount:.2f}",
                category=r.category,
                expense_date=r.expense_date,
                note=r.note,
                created_at=r.created_at,
            )
            for r in records
        ]
        return ExpenseListResponse(items=items, total=f"{total:.2f}")

    def create_expense(self, payload: ExpenseCreate) -> ExpenseResponse:
        record = self._repo.create(
            amount=payload.amount,
            category=payload.category,
            expense_date=payload.expense_date,
            note=payload.note,
        )
        return ExpenseResponse(
            id=record.id,
            amount=f"{record.amount:.2f}",
            category=record.category,
            expense_date=record.expense_date,
            note=record.note,
            created_at=record.created_at,
        )

    def delete_expense(self, expense_id: str) -> bool:
        return self._repo.delete(expense_id)


expense_service = ExpenseService(expense_repository)
