from fastapi import APIRouter, status

from app.core.logging import logger
from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalListResponse,
    SavingsGoalResponse,
    SavingsTransactionRequest,
)
from app.services.savings_goal_service import savings_goal_service

router = APIRouter(prefix="/savings-goals", tags=["savings-goals"])


@router.get("", response_model=SavingsGoalListResponse)
def list_savings_goals() -> SavingsGoalListResponse:
    return savings_goal_service.list_goals()


@router.post(
    "",
    response_model=SavingsGoalResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_savings_goal(payload: SavingsGoalCreate) -> SavingsGoalResponse:
    created = savings_goal_service.create_goal(payload)
    logger.info("Created savings goal id=%s", created.id)
    return created


@router.post("/{goal_id}/deposit", response_model=SavingsGoalResponse)
def deposit_savings(
    goal_id: str,
    payload: SavingsTransactionRequest,
) -> SavingsGoalResponse:
    updated = savings_goal_service.deposit(goal_id=goal_id, amount=payload.amount)
    logger.info("Deposited to savings goal id=%s", goal_id)
    return updated


@router.post("/{goal_id}/withdraw", response_model=SavingsGoalResponse)
def withdraw_savings(
    goal_id: str,
    payload: SavingsTransactionRequest,
) -> SavingsGoalResponse:
    updated = savings_goal_service.withdraw(goal_id=goal_id, amount=payload.amount)
    logger.info("Withdrew from savings goal id=%s", goal_id)
    return updated
