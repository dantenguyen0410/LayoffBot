from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from app.main import app

client = TestClient(app)


def test_create_savings_goal_deposit_and_progress_calculation() -> None:
    create_resp = client.post(
        "/api/v1/savings-goals",
        json={
            "name": "Emergency Fund",
            "target_amount": 1000.00,
            "target_date": "2027-01-01",
        },
    )
    assert create_resp.status_code == 201
    goal = create_resp.json()
    goal_id = goal["id"]
    assert goal["name"] == "Emergency Fund"
    assert Decimal(str(goal["target_amount"])) == Decimal("1000.00")
    assert Decimal(str(goal["saved_amount"])) == Decimal("0.00")
    assert Decimal(str(goal["remaining_amount"])) == Decimal("1000.00")
    assert goal["progress_percentage"] == pytest.approx(0.0)
    assert goal["target_date"] == "2027-01-01"

    dep1_resp = client.post(
        f"/api/v1/savings-goals/{goal_id}/deposit",
        json={"amount": 250.00},
    )
    assert dep1_resp.status_code == 200
    dep1 = dep1_resp.json()
    assert Decimal(str(dep1["saved_amount"])) == Decimal("250.00")
    assert Decimal(str(dep1["remaining_amount"])) == Decimal("750.00")
    assert dep1["progress_percentage"] == pytest.approx(25.0)

    dep2_resp = client.post(
        f"/api/v1/savings-goals/{goal_id}/deposit",
        json={"amount": 800.00},
    )
    assert dep2_resp.status_code == 200
    dep2 = dep2_resp.json()
    assert Decimal(str(dep2["saved_amount"])) == Decimal("1050.00")
    assert Decimal(str(dep2["remaining_amount"])) == Decimal("0.00")
    assert dep2["progress_percentage"] == pytest.approx(100.0)

    list_resp = client.get("/api/v1/savings-goals")
    assert list_resp.status_code == 200
    ids = [item["id"] for item in list_resp.json()["items"]]
    assert goal_id in ids


def test_withdraw_valid_and_block_over_withdrawal() -> None:
    create_resp = client.post(
        "/api/v1/savings-goals",
        json={"name": "Vacation Jar", "target_amount": 500.00},
    )
    assert create_resp.status_code == 201
    goal_id = create_resp.json()["id"]

    dep_resp = client.post(
        f"/api/v1/savings-goals/{goal_id}/deposit",
        json={"amount": 200.00},
    )
    assert dep_resp.status_code == 200

    valid_withdraw = client.post(
        f"/api/v1/savings-goals/{goal_id}/withdraw",
        json={"amount": 50.00},
    )
    assert valid_withdraw.status_code == 200
    assert Decimal(str(valid_withdraw.json()["saved_amount"])) == Decimal("150.00")
    assert Decimal(str(valid_withdraw.json()["remaining_amount"])) == Decimal("350.00")
    assert valid_withdraw.json()["progress_percentage"] == pytest.approx(30.0)

    over_withdraw = client.post(
        f"/api/v1/savings-goals/{goal_id}/withdraw",
        json={"amount": 200.00},
    )
    assert over_withdraw.status_code in (400, 422)

    list_resp = client.get("/api/v1/savings-goals")
    assert list_resp.status_code == 200
    matching = [item for item in list_resp.json()["items"] if item["id"] == goal_id]
    assert len(matching) == 1
    assert Decimal(str(matching[0]["saved_amount"])) == Decimal("150.00")


@pytest.mark.parametrize("invalid_amount", [0, -10, -0.01])
def test_reject_non_positive_savings_amounts(invalid_amount: float) -> None:
    bad_goal = client.post(
        "/api/v1/savings-goals",
        json={"name": "Invalid Target", "target_amount": invalid_amount},
    )
    assert bad_goal.status_code == 422

    goal_resp = client.post(
        "/api/v1/savings-goals",
        json={"name": "Validation Jar", "target_amount": 100.00},
    )
    assert goal_resp.status_code == 201
    goal_id = goal_resp.json()["id"]

    bad_dep = client.post(
        f"/api/v1/savings-goals/{goal_id}/deposit",
        json={"amount": invalid_amount},
    )
    assert bad_dep.status_code == 422

    bad_wd = client.post(
        f"/api/v1/savings-goals/{goal_id}/withdraw",
        json={"amount": invalid_amount},
    )
    assert bad_wd.status_code == 422


def test_savings_goal_not_found_returns_404() -> None:
    missing_id = str(uuid4())
    dep_resp = client.post(
        f"/api/v1/savings-goals/{missing_id}/deposit",
        json={"amount": 10.00},
    )
    assert dep_resp.status_code == 404

    wd_resp = client.post(
        f"/api/v1/savings-goals/{missing_id}/withdraw",
        json={"amount": 10.00},
    )
    assert wd_resp.status_code == 404


def test_bills_and_savings_operations_do_not_affect_expenses() -> None:
    before_expenses_resp = client.get("/api/v1/expenses")
    assert before_expenses_resp.status_code == 200
    before_expenses = before_expenses_resp.json()

    bill_resp = client.post(
        "/api/v1/recurring-bills",
        json={"name": "Isolation Test Bill", "expected_amount": 45.00, "due_day": 12},
    )
    assert bill_resp.status_code == 201
    bill_id = bill_resp.json()["id"]
    client.put(f"/api/v1/recurring-bills/{bill_id}/payments/2026-05", json={"is_paid": True})
    client.delete(f"/api/v1/recurring-bills/{bill_id}")

    goal_resp = client.post(
        "/api/v1/savings-goals",
        json={"name": "Isolation Test Jar", "target_amount": 300.00},
    )
    assert goal_resp.status_code == 201
    goal_id = goal_resp.json()["id"]
    client.post(f"/api/v1/savings-goals/{goal_id}/deposit", json={"amount": 100.00})
    client.post(f"/api/v1/savings-goals/{goal_id}/withdraw", json={"amount": 25.00})

    after_expenses_resp = client.get("/api/v1/expenses")
    assert after_expenses_resp.status_code == 200
    assert after_expenses_resp.json() == before_expenses
