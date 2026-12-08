from datetime import UTC, datetime
import re

from fastapi import HTTPException, status

from app.repositories.recurring_bill_repository import (
    RecurringBillRepository,
    recurring_bill_repository,
)
from app.schemas.recurring_bill import (
    MONTH_PATTERN,
    BillDeleteResponse,
    BillPaymentResponse,
    RecurringBillCreate,
    RecurringBillCreatedResponse,
    RecurringBillItem,
    RecurringBillListResponse,
)

_MONTH_REGEX = re.compile(MONTH_PATTERN)


class RecurringBillService:
    def __init__(self, repository: RecurringBillRepository) -> None:
        self._repo = repository

    @staticmethod
    def _resolve_month(month: str | None) -> str:
        if month is None:
            return datetime.now(UTC).strftime("%Y-%m")
        if not _MONTH_REGEX.match(month):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Month must be in YYYY-MM format (01-12)",
            )
        return month

    def _count_unpaid(self, billing_month: str) -> int:
        bills = self._repo.list_bills()
        unpaid = 0
        for bill in bills:
            payment = self._repo.get_payment(bill.id, billing_month)
            if payment is None or not payment.is_paid:
                unpaid += 1
        return unpaid

    def list_bills(self, month: str | None = None) -> RecurringBillListResponse:
        target_month = self._resolve_month(month)
        bills = self._repo.list_bills()
        items: list[RecurringBillItem] = []
        unpaid_count = 0
        for bill in bills:
            payment = self._repo.get_payment(bill.id, target_month)
            is_paid = payment.is_paid if payment is not None else False
            paid_at = payment.paid_at if payment is not None else None
            if not is_paid:
                unpaid_count += 1
            items.append(
                RecurringBillItem(
                    id=bill.id,
                    name=bill.name,
                    expected_amount=f"{bill.expected_amount:.2f}",
                    due_day=bill.due_day,
                    is_paid=is_paid,
                    paid_at=paid_at,
                )
            )
        return RecurringBillListResponse(
            month=target_month,
            unpaid_count=unpaid_count,
            items=items,
        )

    def create_bill(
        self, payload: RecurringBillCreate
    ) -> RecurringBillCreatedResponse:
        record = self._repo.create_bill(
            name=payload.name,
            expected_amount=payload.expected_amount,
            due_day=payload.due_day,
        )
        return RecurringBillCreatedResponse(
            id=record.id,
            name=record.name,
            expected_amount=f"{record.expected_amount:.2f}",
            due_day=record.due_day,
            is_paid=False,
            created_at=record.created_at,
        )

    def set_payment_status(
        self, bill_id: str, month: str, is_paid: bool
    ) -> BillPaymentResponse:
        target_month = self._resolve_month(month)
        bill = self._repo.get_bill(bill_id)
        if bill is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring bill not found",
            )
        payment = self._repo.upsert_payment(bill_id, target_month, is_paid)
        return BillPaymentResponse(
            bill_id=bill_id,
            month=target_month,
            is_paid=payment.is_paid,
            paid_at=payment.paid_at,
            unpaid_count=self._count_unpaid(target_month),
        )

    def delete_bill(self, bill_id: str) -> BillDeleteResponse:
        deleted = self._repo.delete_bill(bill_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring bill not found",
            )
        return BillDeleteResponse(deleted=True, bill_id=bill_id)


recurring_bill_service = RecurringBillService(recurring_bill_repository)
