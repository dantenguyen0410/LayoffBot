from decimal import Decimal
from uuid import UUID

from fastapi import Depends

from app.repositories.expense_repository import (
    ExpenseRecord,
    ExpenseRepository,
    get_expense_repository,
)
from app.schemas.expense import (
    ORDERED_CATEGORIES,
    CategoryTotal,
    ExpenseCategory,
    ExpenseCreate,
    ExpenseDeletedPayload,
    ExpenseDeleteResponse,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseSummaryResponse,
)


class ExpenseNotFoundError(Exception):
    def __init__(self, expense_id: UUID) -> None:
        super().__init__(f"Expense {expense_id} not found")
        self.expense_id = expense_id


class ExpenseService:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    def create_expense(self, payload: ExpenseCreate) -> ExpenseResponse:
        record = self._repository.create(
            amount=payload.amount,
            category=payload.category,
            expense_date=payload.expense_date,
            note=payload.note.strip(),
        )
        return self._to_response(record)

    def list_expenses(
        self,
        year: int | None = None,
        month: int | None = None,
        category: ExpenseCategory | None = None,
    ) -> ExpenseListResponse:
        records = self._repository.list_expenses(
            year=year,
            month=month,
            category=category,
        )
        items = [self._to_response(record) for record in records]
        return ExpenseListResponse(items=items, total_count=len(items))

    def delete_expense(self, expense_id: UUID) -> ExpenseDeleteResponse:
        deleted = self._repository.delete(expense_id)
        if deleted is None:
            raise ExpenseNotFoundError(expense_id)
        return ExpenseDeleteResponse(
            deleted=True,
            expense=ExpenseDeletedPayload(
                id=deleted.id,
                amount=deleted.amount,
                category=deleted.category,
                expense_date=deleted.expense_date,
                note=deleted.note,
            ),
        )

    def get_monthly_summary(
        self,
        year: int,
        month: int,
    ) -> ExpenseSummaryResponse:
        records = self._repository.list_expenses(year=year, month=month)
        totals: dict[ExpenseCategory, Decimal] = {
            cat: Decimal("0.00") for cat in ORDERED_CATEGORIES
        }
        counts: dict[ExpenseCategory, int] = {
            cat: 0 for cat in ORDERED_CATEGORIES
        }
        monthly_total = Decimal("0.00")

        for record in records:
            totals[record.category] += record.amount
            counts[record.category] += 1
            monthly_total += record.amount

        category_totals = [
            CategoryTotal(
                category=cat,
                total=totals[cat].quantize(Decimal("0.01")),
                count=counts[cat],
            )
            for cat in ORDERED_CATEGORIES
        ]
        return ExpenseSummaryResponse(
            year=year,
            month=month,
            monthly_total=monthly_total.quantize(Decimal("0.01")),
            category_totals=category_totals,
        )

    @staticmethod
    def _to_response(record: ExpenseRecord) -> ExpenseResponse:
        return ExpenseResponse(
            id=record.id,
            amount=record.amount,
            category=record.category,
            expense_date=record.expense_date,
            note=record.note,
            created_at=record.created_at,
        )


def get_expense_service(
    repository: ExpenseRepository = Depends(get_expense_repository),
) -> ExpenseService:
    return ExpenseService(repository)
