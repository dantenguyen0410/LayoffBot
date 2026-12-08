from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    amount: Decimal = Field(..., gt=0)
    category: str = Field(..., min_length=1, max_length=60)
    expense_date: date
    note: str | None = Field(default=None, max_length=255)

    @field_validator("category")
    @classmethod
    def strip_category(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category must not be blank")
        return cleaned


class ExpenseResponse(BaseModel):
    id: str
    amount: str
    category: str
    expense_date: date
    note: str | None = None
    created_at: datetime


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    total: str
