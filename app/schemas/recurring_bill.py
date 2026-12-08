from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

MONTH_PATTERN = r"^[0-9]{4}-(0[1-9]|1[0-2])$"


class RecurringBillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    expected_amount: Decimal = Field(..., gt=0)
    due_day: int = Field(..., ge=1, le=31)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Bill name must not be blank")
        return cleaned


class RecurringBillCreatedResponse(BaseModel):
    id: str
    name: str
    expected_amount: str
    due_day: int
    is_paid: bool = False
    created_at: datetime


class RecurringBillItem(BaseModel):
    id: str
    name: str
    expected_amount: str
    due_day: int
    is_paid: bool
    paid_at: datetime | None = None


class RecurringBillListResponse(BaseModel):
    month: str
    unpaid_count: int = Field(..., ge=0)
    items: list[RecurringBillItem]


class BillPaymentUpdate(BaseModel):
    is_paid: bool


class BillPaymentResponse(BaseModel):
    bill_id: str
    month: str
    is_paid: bool
    paid_at: datetime | None = None
    unpaid_count: int = Field(..., ge=0)


class BillDeleteResponse(BaseModel):
    deleted: bool = True
    bill_id: str
