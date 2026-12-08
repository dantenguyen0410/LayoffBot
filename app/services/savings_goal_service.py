from decimal import Decimal

from fastapi import HTTPException, status

from app.repositories.savings_goal_repository import (
    SavingsGoalRecord,
    SavingsGoalRepository,
    savings_goal_repository,
)
from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalListResponse,
    SavingsGoalResponse,
)


class SavingsGoalService:
    def __init__(self, repository: SavingsGoalRepository) -> None:
        self._repo = repository

    @staticmethod
    def _to_response(goal: SavingsGoalRecord) -> SavingsGoalResponse:
        remaining = max(
            Decimal("0.00"), goal.target_amount - goal.saved_amount
        ).quantize(Decimal("0.01"))
        raw_pct = (goal.saved_amount / goal.target_amount) * Decimal("100")
        capped_pct = min(Decimal("100.00"), raw_pct).quantize(Decimal("0.01"))
        return SavingsGoalResponse(
            id=goal.id,
            name=goal.name,
            target_amount=f"{goal.target_amount:.2f}",
            saved_amount=f"{goal.saved_amount:.2f}",
            remaining_amount=f"{remaining:.2f}",
            progress_percentage=float(capped_pct),
            target_date=goal.target_date,
        )

    def list_goals(self) -> SavingsGoalListResponse:
        goals = self._repo.list_goals()
        return SavingsGoalListResponse(
            items=[self._to_response(g) for g in goals]
        )

    def create_goal(self, payload: SavingsGoalCreate) -> SavingsGoalResponse:
        goal = self._repo.create_goal(
            name=payload.name,
            target_amount=payload.target_amount,
            target_date=payload.target_date,
        )
        return self._to_response(goal)

    def deposit(self, goal_id: str, amount: Decimal) -> SavingsGoalResponse:
        goal = self._repo.deposit(goal_id, amount)
        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Savings goal not found",
            )
        return self._to_response(goal)

    def withdraw(self, goal_id: str, amount: Decimal) -> SavingsGoalResponse:
        goal, succeeded = self._repo.withdraw(goal_id, amount)
        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Savings goal not found",
            )
        if not succeeded:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Withdrawal amount exceeds current saved balance",
            )
        return self._to_response(goal)


savings_goal_service = SavingsGoalService(savings_goal_repository)
