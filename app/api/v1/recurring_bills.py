from fastapi import APIRouter, Query, status

from app.core.logging import logger
from app.schemas.recurring_bill import (
    BillDeleteResponse,
    BillPaymentResponse,
    BillPaymentUpdate,
    RecurringBillCreate,
    RecurringBillCreatedResponse,
    RecurringBillListResponse,
)
from app.services.recurring_bill_service import recurring_bill_service

router = APIRouter(prefix="/recurring-bills", tags=["recurring-bills"])


@router.get("", response_model=RecurringBillListResponse)
def list_recurring_bills(
    month: str | None = Query(
        default=None,
        description="Target calendar month in YYYY-MM format",
    ),
) -> RecurringBillListResponse:
    return recurring_bill_service.list_bills(month=month)


@router.post(
    "",
    response_model=RecurringBillCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_recurring_bill(
    payload: RecurringBillCreate,
) -> RecurringBillCreatedResponse:
    created = recurring_bill_service.create_bill(payload)
    logger.info("Created recurring bill id=%s", created.id)
    return created


@router.put(
    "/{bill_id}/payments/{month}",
    response_model=BillPaymentResponse,
)
def update_bill_payment(
    bill_id: str,
    month: str,
    payload: BillPaymentUpdate,
) -> BillPaymentResponse:
    result = recurring_bill_service.set_payment_status(
        bill_id=bill_id,
        month=month,
        is_paid=payload.is_paid,
    )
    logger.info(
        "Updated bill payment bill_id=%s month=%s is_paid=%s",
        bill_id,
        month,
        payload.is_paid,
    )
    return result


@router.delete("/{bill_id}", response_model=BillDeleteResponse)
def delete_recurring_bill(bill_id: str) -> BillDeleteResponse:
    result = recurring_bill_service.delete_bill(bill_id)
    logger.info("Deleted recurring bill id=%s", bill_id)
    return result
