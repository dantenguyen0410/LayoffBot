from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from app.main import app

client = TestClient(app)


def test_create_and_list_recurring_bill_happy_path() -> None:
    payload = {
        "name": "Fiber Internet",
        "expected_amount": 65.50,
        "due_day": 15,
    }
    create_resp = client.post("/api/v1/recurring-bills", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    bill_id = created["id"]
    assert created["name"] == "Fiber Internet"
    assert Decimal(str(created["expected_amount"])) == Decimal("65.50")
    assert created["due_day"] == 15
    assert created["is_paid"] is False

    list_resp = client.get("/api/v1/recurring-bills", params={"month": "2026-05"})
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["month"] == "2026-05"
    assert data["unpaid_count"] >= 1
    matching = [item for item in data["items"] if item["id"] == bill_id]
    assert len(matching) == 1
    assert matching[0]["is_paid"] is False

    cleanup_resp = client.delete(f"/api/v1/recurring-bills/{bill_id}")
    assert cleanup_resp.status_code == 200


def test_toggle_payment_status_isolated_per_month() -> None:
    create_resp = client.post(
        "/api/v1/recurring-bills",
        json={"name": "Electric Utility", "expected_amount": 120.00, "due_day": 5},
    )
    assert create_resp.status_code == 201
    bill_id = create_resp.json()["id"]

    before_may = client.get("/api/v1/recurring-bills", params={"month": "2026-05"}).json()
    initial_unpaid_may = before_may["unpaid_count"]

    pay_resp = client.put(
        f"/api/v1/recurring-bills/{bill_id}/payments/2026-05",
        json={"is_paid": True},
    )
    assert pay_resp.status_code == 200
    pay_data = pay_resp.json()
    assert pay_data["bill_id"] == bill_id
    assert pay_data["month"] == "2026-05"
    assert pay_data["is_paid"] is True
    assert pay_data["unpaid_count"] == initial_unpaid_may - 1

    june_resp = client.get("/api/v1/recurring-bills", params={"month": "2026-06"})
    assert june_resp.status_code == 200
    june_items = [item for item in june_resp.json()["items"] if item["id"] == bill_id]
    assert len(june_items) == 1
    assert june_items[0]["is_paid"] is False

    unpay_resp = client.put(
        f"/api/v1/recurring-bills/{bill_id}/payments/2026-05",
        json={"is_paid": False},
    )
    assert unpay_resp.status_code == 200
    assert unpay_resp.json()["is_paid"] is False
    assert unpay_resp.json()["unpaid_count"] == initial_unpaid_may

    client.delete(f"/api/v1/recurring-bills/{bill_id}")


def test_delete_recurring_bill_removes_from_checklist() -> None:
    create_resp = client.post(
        "/api/v1/recurring-bills",
        json={"name": "Streaming Plan", "expected_amount": 15.99, "due_day": 20},
    )
    assert create_resp.status_code == 201
    bill_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/v1/recurring-bills/{bill_id}")
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted"] is True
    assert delete_resp.json()["bill_id"] == bill_id

    list_resp = client.get("/api/v1/recurring-bills", params={"month": "2026-05"})
    assert list_resp.status_code == 200
    ids = [item["id"] for item in list_resp.json()["items"]]
    assert bill_id not in ids


@pytest.mark.parametrize("invalid_amount", [0, -1, -50.25])
def test_reject_non_positive_bill_amount(invalid_amount: float) -> None:
    resp = client.post(
        "/api/v1/recurring-bills",
        json={"name": "Bad Amount Bill", "expected_amount": invalid_amount, "due_day": 10},
    )
    assert resp.status_code == 422


@pytest.mark.parametrize("invalid_due_day", [0, 32, -3])
def test_reject_invalid_due_day(invalid_due_day: int) -> None:
    resp = client.post(
        "/api/v1/recurring-bills",
        json={"name": "Bad Due Day Bill", "expected_amount": 25.00, "due_day": invalid_due_day},
    )
    assert resp.status_code == 422


def test_recurring_bill_not_found_and_invalid_month() -> None:
    bad_month_resp = client.get("/api/v1/recurring-bills", params={"month": "2026-13"})
    assert bad_month_resp.status_code == 422

    missing_id = str(uuid4())
    put_resp = client.put(
        f"/api/v1/recurring-bills/{missing_id}/payments/2026-05",
        json={"is_paid": True},
    )
    assert put_resp.status_code == 404

    del_resp = client.delete(f"/api/v1/recurring-bills/{missing_id}")
    assert del_resp.status_code == 404
