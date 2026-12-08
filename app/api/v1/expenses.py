from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.expense import (
    ExpenseCategory,
    ExpenseCreate,
    ExpenseDeleteResponse,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseSummaryResponse,
)
from app.services.expense_service import expense_service

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.get("", response_model=ExpenseListResponse)
def list_expenses(
    category: ExpenseCategory | None = Query(default=None),
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
) -> ExpenseListResponse:
    return expense_service.list_expenses(category=category, month=month, year=year)


@router.get("/summary", response_model=ExpenseSummaryResponse)
def get_expense_summary(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
) -> ExpenseSummaryResponse:
    return expense_service.get_monthly_summary(month=month, year=year)


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_expense(payload: ExpenseCreate) -> ExpenseResponse:
    return expense_service.create_expense(payload)


@router.delete("/{expense_id}", response_model=ExpenseDeleteResponse)
def delete_expense(expense_id: str) -> ExpenseDeleteResponse:
    deleted_expense = expense_service.delete_expense(expense_id)
    if deleted_expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )
    return ExpenseDeleteResponse(
        deleted=True,
        id=expense_id,
    )
