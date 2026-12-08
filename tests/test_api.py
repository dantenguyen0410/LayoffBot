from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

ALL_CATEGORIES = {
    "Food & Dining",
    "Transport",
    "Shopping",
    "Other",
}


def _create_expense(
    amount: float | str,
    category: str,
    expense_date: str | None = None,
    note: str | None = None,
):
    payload: dict[str, object] = {
        "amount": amount,
        "category": category,
    }
    if expense_date is not None:
        payload["expense_date"] = expense_date
    if note is not None:
        payload["note"] = note
    return client.post("/api/v1/expenses", json=payload)


def test_health_check_without_auth() -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_expense_defaults_date_and_optional_note() -> None:
    resp = _create_expense(14.75, "Food & Dining")
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data["id"]
    assert Decimal(str(data["amount"])) == Decimal("14.75")
    assert data["category"] == "Food & Dining"
    assert data["expense_date"] == date.today().isoformat()
    assert data["note"] == ""
    assert "created_at" in data

    # Cleanup created record
    del_resp = client.delete(f"/api/v1/expenses/{data['id']}")
    assert del_resp.status_code == 200


def test_reject_non_positive_and_non_numeric_amounts_r1_01() -> None:
    for invalid_amount in (0, -5.25, "abc"):
        resp = _create_expense(invalid_amount, "Transport", "2025-01-15")
        assert resp.status_code == 422


def test_reject_invalid_category_r1_02() -> None:
    resp = _create_expense(10.00, "Entertainment", "2025-01-15")
    assert resp.status_code == 422


def test_list_expenses_newest_first_ordering_r1_03() -> None:
    r_old = _create_expense(5.00, "Other", "2025-03-01", "older")
    r_same_1 = _create_expense(8.00, "Food & Dining", "2025-03-10", "first")
    r_same_2 = _create_expense(12.00, "Shopping", "2025-03-10", "second")
    assert r_old.status_code in (200, 201)
    assert r_same_1.status_code in (200, 201)
    assert r_same_2.status_code in (200, 201)

    ids = [r_old.json()["id"], r_same_1.json()["id"], r_same_2.json()["id"]]
    try:
        list_resp = client.get("/api/v1/expenses", params={"year": 2025, "month": 3})
        assert list_resp.status_code == 200
        body = list_resp.json()
        assert body["total_count"] == 3
        returned_ids = [item["id"] for item in body["items"]]
        assert returned_ids == [ids[2], ids[1], ids[0]]
    finally:
        for expense_id in ids:
            client.delete(f"/api/v1/expenses/{expense_id}")


def test_filter_by_category_and_empty_state_r1_06() -> None:
    r_trans = _create_expense(18.50, "Transport", "2025-04-05", "metro")
    r_shop = _create_expense(40.00, "Shopping", "2025-04-06", "shoes")
    assert r_trans.status_code in (200, 201)
    assert r_shop.status_code in (200, 201)

    ids = [r_trans.json()["id"], r_shop.json()["id"]]
    try:
        resp_match = client.get(
            "/api/v1/expenses",
            params={"year": 2025, "month": 4, "category": "Transport"},
        )
        assert resp_match.status_code == 200
        match_body = resp_match.json()
        assert match_body["total_count"] == 1
        assert match_body["items"][0]["category"] == "Transport"

        resp_empty = client.get(
            "/api/v1/expenses",
            params={"year": 2025, "month": 4, "category": "Other"},
        )
        assert resp_empty.status_code == 200
        empty_body = resp_empty.json()
        assert empty_body["total_count"] == 0
        assert empty_body["items"] == []
    finally:
        for expense_id in ids:
            client.delete(f"/api/v1/expenses/{expense_id}")


def test_monthly_summary_exact_totals_and_all_categories_r1_05() -> None:
    r1 = _create_expense(12.30, "Food & Dining", "2025-05-02", "lunch")
    r2 = _create_expense(7.70, "Food & Dining", "2025-05-03", "coffee")
    r3 = _create_expense(15.50, "Transport", "2025-05-04", "taxi")
    assert r1.status_code in (200, 201)
    assert r2.status_code in (200, 201)
    assert r3.status_code in (200, 201)

    ids = [r1.json()["id"], r2.json()["id"], r3.json()["id"]]
    try:
        summary_resp = client.get(
            "/api/v1/expenses/summary",
            params={"year": 2025, "month": 5},
        )
        assert summary_resp.status_code == 200
        summary = summary_resp.json()
        assert summary["year"] == 2025
        assert summary["month"] == 5
        assert Decimal(str(summary["monthly_total"])) == Decimal("35.50")

        by_cat = {row["category"]: row for row in summary["category_totals"]}
        assert set(by_cat.keys()) == ALL_CATEGORIES
        assert Decimal(str(by_cat["Food & Dining"]["total"])) == Decimal("20.00")
        assert by_cat["Food & Dining"]["count"] == 2
        assert Decimal(str(by_cat["Transport"]["total"])) == Decimal("15.50")
        assert by_cat["Transport"]["count"] == 1
        assert Decimal(str(by_cat["Shopping"]["total"])) == Decimal("0.00")
        assert by_cat["Shopping"]["count"] == 0
        assert Decimal(str(by_cat["Other"]["total"])) == Decimal("0.00")
        assert by_cat["Other"]["count"] == 0
    finally:
        for expense_id in ids:
            client.delete(f"/api/v1/expenses/{expense_id}")


def test_delete_expense_returns_payload_and_updates_summary_r1_04() -> None:
    create_resp = _create_expense(25.00, "Shopping", "2025-06-12", "book")
    assert create_resp.status_code in (200, 201)
    created = create_resp.json()
    expense_id = created["id"]

    del_resp = client.delete(f"/api/v1/expenses/{expense_id}")
    assert del_resp.status_code == 200
    del_body = del_resp.json()
    assert del_body["deleted"] is True
    assert del_body["expense"]["id"] == expense_id
    assert Decimal(str(del_body["expense"]["amount"])) == Decimal("25.00")
    assert del_body["expense"]["category"] == "Shopping"

    list_resp = client.get("/api/v1/expenses", params={"year": 2025, "month": 6})
    assert list_resp.status_code == 200
    assert list_resp.json()["total_count"] == 0

    summary_resp = client.get(
        "/api/v1/expenses/summary",
        params={"year": 2025, "month": 6},
    )
    assert summary_resp.status_code == 200
    assert Decimal(str(summary_resp.json()["monthly_total"])) == Decimal("0.00")


def test_delete_non_existent_expense_returns_404() -> None:
    missing_id = str(uuid4())
    resp = client.delete(f"/api/v1/expenses/{missing_id}")
    assert resp.status_code == 404
