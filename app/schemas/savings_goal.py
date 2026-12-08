from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class SavingsGoalCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    target_amount: Decimal = Field(..., gt=0)
    target_date: date | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Goal name must not be blank")
        return cleaned


class SavingsTransactionRequest(BaseModel):
    amount: Decimal = Field(..., gt=0)


class SavingsGoalResponse(BaseModel):
    id: str
    name: str
    target_amount: str
    saved_amount: str
    remaining_amount: str
    progress_percentage: float = Field(..., ge=0, le=100)
    target_date: date | None = None


class SavingsGoalListResponse(BaseModel):
    items: list[SavingsGoalResponse]
