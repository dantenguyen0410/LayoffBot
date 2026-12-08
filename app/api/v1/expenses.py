from fastapi import APIRouter, HTTPException, status

from app.schemas.expense import ExpenseCreate, ExpenseListResponse, ExpenseResponse
from app.services.expense_service import expense_service

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.get("", response_model=ExpenseListResponse)
def list_expenses() -> ExpenseListResponse:
    return expense_service.list_expenses()


@router.post(
    "", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED
)
def create_expense(payload: ExpenseCreate) -> ExpenseResponse:
    return expense_service.create_expense(payload)


@router.delete("/{expense_id}")
def delete_expense(expense_id: str) -> dict[str, bool | str]:
    if not expense_service.delete_expense(expense_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )
    return {"deleted": True, "id": expense_id}
