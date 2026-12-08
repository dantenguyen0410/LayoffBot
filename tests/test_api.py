from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

ALLOWED_CATEGORIES = (
    "Food & Dining",
    "Transport",
    "Shopping",
    "Other",
)


def _create_expense(
    amount: str,
    category: str,
    expense_date: str | None = None,
    note: str = "",
) -> dict:
    payload: dict[str, str] = {
        "amount": amount,
        "category": category,
        "note": note,
    }
    if expense_date is not None:
        payload["expense_date"] = expense_date
    resp = client.post("/api/v1/expenses", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_health_check() -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_list_expenses_r1_01_r1_02() -> None:
    created = _create_expense("12.50", "Food & Dining", note="Coffee")
    try:
        assert Decimal(str(created["amount"])) == Decimal("12.50")
        assert created["category"] == "Food & Dining"
        assert created["expense_date"] == date.today().isoformat()
    finally:
        client.delete(f"/api/v1/expenses/{created['id']}")

    invalid_amount = client.post(
        "/api/v1/expenses",
        json={"amount": 0, "category": "Other"},
    )
    assert invalid_amount.status_code == 422

    invalid_category = client.post(
        "/api/v1/expenses",
        json={"amount": "5.00", "category": "Invalid"},
    )
    assert invalid_category.status_code == 422


def test_monthly_summary_exact_totals_and_all_categories_r1_05() -> None:
    created_ids: list[str] = []
    try:
        e1 = _create_expense("11.20", "Food & Dining", "2025-05-03", "Lunch")
        e2 = _create_expense("8.80", "Transport", "2025-05-04", "Train")
        created_ids.extend([e1["id"], e2["id"]])

        resp = client.get(
            "/api/v1/expenses/summary",
            params={"month": 5, "year": 2025},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert Decimal(str(data["monthly_total"])) == Decimal("20.00")
        assert Decimal(str(data["total_amount"])) == Decimal("20.00")
        for category in ALLOWED_CATEGORIES:
            assert category in data["by_category"]
    finally:
        for expense_id in created_ids:
            client.delete(f"/api/v1/expenses/{expense_id}")


def test_delete_expense_returns_payload_and_updates_summary_r1_04() -> None:
    created = _create_expense("15.00", "Shopping", "2025-06-10", "Shirt")
    expense_id = created["id"]

    del_resp = client.delete(f"/api/v1/expenses/{expense_id}")
    assert del_resp.status_code == 200
    assert del_resp.json() == {"deleted": True, "id": expense_id}

    summary_resp = client.get(
        "/api/v1/expenses/summary",
        params={"month": 6, "year": 2025},
    )
    assert summary_resp.status_code == 200
    assert Decimal(str(summary_resp.json()["total_amount"])) == Decimal("0.00")

    missing_resp = client.delete(f"/api/v1/expenses/{uuid4()}")
    assert missing_resp.status_code == 404
