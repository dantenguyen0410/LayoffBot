from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from threading import Lock
from uuid import uuid4


@dataclass
class SavingsGoalRecord:
    id: str
    name: str
    target_amount: Decimal
    saved_amount: Decimal
    target_date: date | None
    created_at: datetime
    updated_at: datetime


class SavingsGoalRepository:
    def __init__(self) -> None:
        self._goals: dict[str, SavingsGoalRecord] = {}
        self._lock = Lock()

    def create_goal(
        self,
        name: str,
        target_amount: Decimal,
        target_date: date | None = None,
    ) -> SavingsGoalRecord:
        now = datetime.now(UTC)
        record = SavingsGoalRecord(
            id=str(uuid4()),
            name=name,
            target_amount=target_amount.quantize(Decimal("0.01")),
            saved_amount=Decimal("0.00"),
            target_date=target_date,
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._goals[record.id] = record
        return record

    def list_goals(self) -> list[SavingsGoalRecord]:
        with self._lock:
            return sorted(self._goals.values(), key=lambda g: g.created_at)

    def get_goal(self, goal_id: str) -> SavingsGoalRecord | None:
        with self._lock:
            return self._goals.get(goal_id)

    def deposit(self, goal_id: str, amount: Decimal) -> SavingsGoalRecord | None:
        quantized = amount.quantize(Decimal("0.01"))
        with self._lock:
            goal = self._goals.get(goal_id)
            if goal is None:
                return None
            goal.saved_amount = (goal.saved_amount + quantized).quantize(
                Decimal("0.01")
            )
            goal.updated_at = datetime.now(UTC)
            return goal

    def withdraw(
        self, goal_id: str, amount: Decimal
    ) -> tuple[SavingsGoalRecord | None, bool]:
        quantized = amount.quantize(Decimal("0.01"))
        with self._lock:
            goal = self._goals.get(goal_id)
            if goal is None:
                return None, False
            if goal.saved_amount < quantized:
                return goal, False
            goal.saved_amount = (goal.saved_amount - quantized).quantize(
                Decimal("0.01")
            )
            goal.updated_at = datetime.now(UTC)
            return goal, True


savings_goal_repository = SavingsGoalRepository()
