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
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _delete_expense_if_exists(expense_id: str) -> None:
    client.delete(f"/api/v1/expenses/{expense_id}")


def test_health_endpoints() -> None:
    root_resp = client.get("/health")
    assert root_resp.status_code == 200
    assert root_resp.json() == {"status": "ok"}

    v1_resp = client.get("/api/v1/health")
    assert v1_resp.status_code == 200
    assert v1_resp.json() == {"status": "ok"}


def test_create_valid_expense() -> None:
    created = _create_expense(
        amount="14.75",
        category="Food & Dining",
        expense_date="2026-04-10",
        note="Lunch bowl",
    )
    try:
        assert "id" in created
        assert Decimal(str(created["amount"])) == Decimal("14.75")
        assert created["category"] == "Food & Dining"
        assert created["expense_date"] == "2026-04-10"
        assert created["note"] == "Lunch bowl"
        assert "created_at" in created
    finally:
        _delete_expense_if_exists(created["id"])


def test_r1_01_reject_zero_and_negative_amounts() -> None:
    for invalid_amount in (0, "0", "0.00", -5, "-0.01"):
        resp = client.post(
            "/api/v1/expenses",
            json={
                "amount": invalid_amount,
                "category": "Transport",
                "expense_date": "2026-04-11",
            },
        )
        assert resp.status_code == 422


def test_r1_02_allowed_categories_and_default_today_date() -> None:
    invalid_resp = client.post(
        "/api/v1/expenses",
        json={
            "amount": "12.00",
            "category": "Entertainment",
            "expense_date": "2026-04-11",
        },
    )
    assert invalid_resp.status_code == 422

    created = _create_expense(amount="8.50", category="Transport", note="Bus fare")
    try:
        assert created["expense_date"] == date.today().isoformat()
        assert created["category"] == "Transport"
    finally:
        _delete_expense_if_exists(created["id"])


def test_r1_04_newest_first_ordering_and_empty_state() -> None:
    older = _create_expense(
        amount="9.00",
        category="Other",
        expense_date="2026-02-05",
        note="Older entry",
    )
    newer = _create_expense(
        amount="19.00",
        category="Shopping",
        expense_date="2026-02-20",
        note="Newer entry",
    )
    try:
        list_resp = client.get("/api/v1/expenses", params={"month": 2, "year": 2026})
        assert list_resp.status_code == 200
        body = list_resp.json()
        ids = [item["id"] for item in body["items"]]
        assert newer["id"] in ids
        assert older["id"] in ids
        assert ids.index(newer["id"]) < ids.index(older["id"])
        assert body["total_count"] >= 2
    finally:
        _delete_expense_if_exists(older["id"])
        _delete_expense_if_exists(newer["id"])

    empty_resp = client.get("/api/v1/expenses", params={"month": 12, "year": 2099})
    assert empty_resp.status_code == 200
    empty_body = empty_resp.json()
    assert empty_body["items"] == []
    assert empty_body["total_count"] == 0


def test_r1_05_monthly_summary_decimal_precision_and_filtering() -> None:
    created_ids: list[str] = []
    try:
        e1 = _create_expense("10.10", "Food & Dining", "2025-07-02", "Coffee")
        e2 = _create_expense("5.25", "Food & Dining", "2025-07-05", "Pastry")
        e3 = _create_expense("3.65", "Transport", "2025-07-10", "Metro")
        e4 = _create_expense("20.00", "Shopping", "2025-07-15", "Book")
        created_ids.extend([e1["id"], e2["id"], e3["id"], e4["id"]])

        filtered = client.get(
            "/api/v1/expenses",
            params={"category": "Food & Dining", "month": 7, "year": 2025},
        )
        assert filtered.status_code == 200
        filtered_body = filtered.json()
        assert filtered_body["total_count"] == 2
        assert all(
            item["category"] == "Food & Dining" for item in filtered_body["items"]
        )

        summary_resp = client.get(
            "/api/v1/expenses/summary",
            params={"month": 7, "year": 2025},
        )
        assert summary_resp.status_code == 200
        summary = summary_resp.json()
        assert summary["month"] == 7
        assert summary["year"] == 2025

        total_amount = Decimal(str(summary["total_amount"]))
        by_category = summary["by_category"]
        for cat in ALLOWED_CATEGORIES:
            assert cat in by_category

        assert Decimal(str(by_category["Food & Dining"])) == Decimal("15.35")
        assert Decimal(str(by_category["Transport"])) == Decimal("3.65")
        assert Decimal(str(by_category["Shopping"])) == Decimal("20.00")
        assert Decimal(str(by_category["Other"])) == Decimal("0.00")

        category_sum = sum(
            (Decimal(str(by_category[cat])) for cat in ALLOWED_CATEGORIES),
            Decimal("0.00"),
        )
        assert category_sum == total_amount == Decimal("39.00")
    finally:
        for expense_id in created_ids:
            _delete_expense_if_exists(expense_id)


def test_r1_03_delete_expense_persists_and_updates_summary() -> None:
    created = _create_expense("25.50", "Shopping", "2025-08-12", "Mistake entry")
    expense_id = created["id"]

    delete_resp = client.delete(f"/api/v1/expenses/{expense_id}")
    assert delete_resp.status_code == 200
    assert delete_resp.json() == {"deleted": True, "id": expense_id}

    list_resp = client.get("/api/v1/expenses", params={"month": 8, "year": 2025})
    assert list_resp.status_code == 200
    remaining_ids = [item["id"] for item in list_resp.json()["items"]]
    assert expense_id not in remaining_ids

    summary_resp = client.get(
        "/api/v1/expenses/summary",
        params={"month": 8, "year": 2025},
    )
    assert summary_resp.status_code == 200
    assert Decimal(str(summary_resp.json()["total_amount"])) == Decimal("0.00")


def test_edge_cases_404_and_422() -> None:
    missing_id = str(uuid4())
    not_found_resp = client.delete(f"/api/v1/expenses/{missing_id}")
    assert not_found_resp.status_code == 404

    bad_month_resp = client.get(
        "/api/v1/expenses/summary",
        params={"month": 13, "year": 2026},
    )
    assert bad_month_resp.status_code == 422

    bad_cat_resp = client.get(
        "/api/v1/expenses",
        params={"category": "InvalidCategory"},
    )
    assert bad_cat_resp.status_code == 422


def test_r1_06_isolation_from_recurring_bills_and_savings_goals() -> None:
    bills_before = client.get("/api/v1/recurring-bills", params={"month": "2026-04"})
    assert bills_before.status_code == 200
    goals_before = client.get("/api/v1/savings-goals")
    assert goals_before.status_code == 200

    created = _create_expense("42.00", "Other", "2026-04-15", "Isolation check")
    _delete_expense_if_exists(created["id"])

    bills_after = client.get("/api/v1/recurring-bills", params={"month": "2026-04"})
    assert bills_after.status_code == 200
    assert bills_after.json() == bills_before.json()

    goals_after = client.get("/api/v1/savings-goals")
    assert goals_after.status_code == 200
    assert goals_after.json() == goals_before.json()
