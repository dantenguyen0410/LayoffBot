from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class ExpenseCategory(StrEnum):
    FOOD_DINING = "Food & Dining"
    TRANSPORT = "Transport"
    SHOPPING = "Shopping"
    OTHER = "Other"


ORDERED_CATEGORIES: tuple[ExpenseCategory, ...] = (
    ExpenseCategory.FOOD_DINING,
    ExpenseCategory.TRANSPORT,
    ExpenseCategory.SHOPPING,
    ExpenseCategory.OTHER,
)


class HealthResponse(BaseModel):
    status: str = "ok"


class ExpenseCreate(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0"), max_digits=12, decimal_places=2)
    category: ExpenseCategory
    expense_date: date = Field(default_factory=date.today)
    note: str = Field(default="", max_length=255)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    amount: Decimal
    category: ExpenseCategory
    expense_date: date
    note: str
    created_at: datetime

    @field_serializer("amount")
    def serialize_amount(self, value: Decimal) -> str:
        return f"{value:.2f}"


class ExpenseDeletedPayload(BaseModel):
    id: UUID
    amount: Decimal
    category: ExpenseCategory
    expense_date: date
    note: str

    @field_serializer("amount")
    def serialize_amount(self, value: Decimal) -> str:
        return f"{value:.2f}"


class ExpenseDeleteResponse(BaseModel):
    deleted: bool = True
    expense: ExpenseDeletedPayload


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    total_count: int


class CategoryTotal(BaseModel):
    category: ExpenseCategory
    total: Decimal
    count: int

    @field_serializer("total")
    def serialize_total(self, value: Decimal) -> str:
        return f"{value:.2f}"


class ExpenseSummaryResponse(BaseModel):
    year: int
    month: int
    monthly_total: Decimal
    category_totals: list[CategoryTotal]

    @field_serializer("monthly_total")
    def serialize_monthly_total(self, value: Decimal) -> str:
        return f"{value:.2f}"
