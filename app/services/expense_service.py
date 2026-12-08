from datetime import date
from decimal import Decimal

from app.repositories.expense_repository import ExpenseRepository, expense_repository
from app.schemas.expense import (
    ExpenseCategory,
    ExpenseCreate,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseSummaryResponse,
)


class ExpenseService:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    def create_expense(self, payload: ExpenseCreate) -> ExpenseResponse:
        return self._repository.create(payload)

    def list_expenses(
        self,
        category: ExpenseCategory | None = None,
        month: int | None = None,
        year: int | None = None,
    ) -> ExpenseListResponse:
        items = self._repository.list(category=category, month=month, year=year)
        return ExpenseListResponse(items=items, total_count=len(items))

    def delete_expense(self, expense_id: str) -> ExpenseResponse | None:
        return self._repository.delete(expense_id)

    def get_monthly_summary(
        self,
        month: int | None = None,
        year: int | None = None,
    ) -> ExpenseSummaryResponse:
        today = date.today()
        target_month = month if month is not None else today.month
        target_year = year if year is not None else today.year

        items = self._repository.list(month=target_month, year=target_year)
        by_category: dict[str, Decimal] = {
            cat.value: Decimal("0.00") for cat in ExpenseCategory
        }
        total = Decimal("0.00")

        for item in items:
            cat_key = item.category.value
            by_category[cat_key] = (by_category[cat_key] + item.amount).quantize(
                Decimal("0.01")
            )
            total = (total + item.amount).quantize(Decimal("0.01"))

        return ExpenseSummaryResponse(
            month=target_month,
            year=target_year,
            total_amount=total,
            monthly_total=total,
            by_category=by_category,
        )


expense_service = ExpenseService(expense_repository)
