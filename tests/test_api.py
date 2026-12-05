"""Integration tests for the FastAPI application."""

import pytest
from fastapi.testclient import TestClient

from expense_tracker.api import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    database_path = tmp_path / "api-test.db"
    monkeypatch.setenv("EXPENSE_DB_PATH", str(database_path))
    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_expense(client):
    created = client.post(
        "/expenses",
        json={
            "amount": "18.50",
            "category": "Food",
            "expense_date": "2026-12-06",
            "note": "Lunch",
        },
    )
    assert created.status_code == 201
    payload = created.json()
    assert payload["amount_cents"] == 1850
    assert payload["category"] == "Food"

    fetched = client.get(f"/expenses/{payload['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == payload


def test_reject_invalid_expense(client):
    response = client.post(
        "/expenses",
        json={"amount": "-2.00", "category": "Food"},
    )
    assert response.status_code == 422


def test_list_filters_and_monthly_analytics(client):
    client.post("/expenses", json={
        "amount": "10.00", "category": "Food", "expense_date": "2026-12-01"
    })
    client.post("/expenses", json={
        "amount": "20.00", "category": "Travel", "expense_date": "2026-12-02"
    })

    filtered = client.get("/expenses", params={"category": "food", "month": "2026-12"})
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1

    report = client.get("/analytics/monthly/2026-12")
    assert report.status_code == 200
    assert report.json()["total_cents"] == 3000
    assert report.json()["expense_count"] == 2


def test_update_and_delete_expense(client):
    created = client.post("/expenses", json={"amount": "8.00", "category": "Coffee"})
    expense_id = created.json()["id"]

    updated = client.patch(
        f"/expenses/{expense_id}",
        json={"amount": "9.50", "note": "Updated"},
    )
    assert updated.status_code == 200
    assert updated.json()["amount_cents"] == 950
    assert updated.json()["note"] == "Updated"

    deleted = client.delete(f"/expenses/{expense_id}")
    assert deleted.status_code == 204
    assert client.get(f"/expenses/{expense_id}").status_code == 404


def test_csv_export(client):
    client.post("/expenses", json={"amount": "3.25", "category": "Coffee"})
    response = client.get("/expenses/export.csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "3.25" in response.text
