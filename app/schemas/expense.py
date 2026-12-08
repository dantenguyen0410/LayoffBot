from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class ExpenseCategory(StrEnum):
    FOOD_AND_DINING = "Food & Dining"
    TRANSPORT = "Transport"
    SHOPPING = "Shopping"
    OTHER = "Other"


class ExpenseCreate(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0"))
    category: ExpenseCategory
    expense_date: date = Field(default_factory=date.today)
    note: str = Field(default="", max_length=255)

    @field_validator("amount")
    @classmethod
    def quantize_amount(cls, value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"))


class ExpenseResponse(BaseModel):
    id: str
    amount: Decimal
    category: ExpenseCategory
    expense_date: date
    note: str
    created_at: datetime


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    total_count: int


class ExpenseDeleteResponse(BaseModel):
    deleted: bool
    id: str


class ExpenseSummaryResponse(BaseModel):
    month: int
    year: int
    total_amount: Decimal
    monthly_total: Decimal
    by_category: dict[str, Decimal]
