from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.schemas.expense import (
    ExpenseCategory,
    ExpenseCreate,
    ExpenseDeleteResponse,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseSummaryResponse,
)
from app.services.expense_service import (
    ExpenseNotFoundError,
    ExpenseService,
    get_expense_service,
)

router = APIRouter(prefix="/expenses")


@router.get("", response_model=ExpenseListResponse)
def list_expenses(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    category: ExpenseCategory | None = Query(default=None),
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseListResponse:
    return service.list_expenses(year=year, month=month, category=category)


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_expense(
    payload: ExpenseCreate,
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseResponse:
    return service.create_expense(payload)


@router.get("/summary", response_model=ExpenseSummaryResponse)
def get_summary(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseSummaryResponse:
    return service.get_monthly_summary(year=year, month=month)


@router.delete("/{expense_id}", response_model=ExpenseDeleteResponse)
def delete_expense(
    expense_id: UUID,
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseDeleteResponse:
    try:
        return service.delete_expense(expense_id)
    except ExpenseNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
