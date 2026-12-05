"""Tests for expense operations and reporting."""

import sqlite3

import pytest

from expense_tracker.database import get_connection
from expense_tracker.expenses import (
    add_expense,
    amount_to_cents,
    delete_expense,
    list_expenses,
    update_expense,
)
from expense_tracker.reports import category_totals, monthly_report


@pytest.fixture
def connection():
    conn = get_connection(":memory:")
    yield conn
    conn.close()


def test_amount_is_stored_as_integer_cents(connection):
    expense_id = add_expense(connection, "12.34", "Food", "2026-12-01")
    expense = list_expenses(connection)[0]
    assert expense["id"] == expense_id
    assert expense["amount_cents"] == 1234


@pytest.mark.parametrize("value", ["0", "-1", "abc", "NaN"])
def test_rejects_invalid_amounts(value):
    with pytest.raises(ValueError):
        amount_to_cents(value)


def test_rejects_empty_category(connection):
    with pytest.raises(ValueError, match="Category"):
        add_expense(connection, "5.00", "   ")


def test_rejects_invalid_date(connection):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        add_expense(connection, "5.00", "Food", "12/01/2026")


def test_filter_expenses_by_category_and_month(connection):
    add_expense(connection, "10.00", "Food", "2026-12-01")
    add_expense(connection, "20.00", "Travel", "2026-12-02")
    add_expense(connection, "30.00", "Food", "2026-11-02")
    assert len(list_expenses(connection, category="food")) == 2
    assert len(list_expenses(connection, month="2026-12")) == 2


def test_update_expense(connection):
    expense_id = add_expense(connection, "10.00", "Food", "2026-12-01")
    assert update_expense(connection, expense_id, amount="15.50", note="Dinner")
    updated = list_expenses(connection)[0]
    assert updated["amount_cents"] == 1550
    assert updated["note"] == "Dinner"


def test_update_requires_a_field(connection):
    with pytest.raises(ValueError, match="at least one"):
        update_expense(connection, 1)


def test_delete_expense(connection):
    expense_id = add_expense(connection, "10.00", "Food")
    assert delete_expense(connection, expense_id)
    assert not delete_expense(connection, expense_id)
    assert list_expenses(connection) == []


def test_category_totals(connection):
    add_expense(connection, "10.00", "Food", "2026-12-01")
    add_expense(connection, "5.00", "Food", "2026-12-02")
    add_expense(connection, "20.00", "Travel", "2026-12-03")
    totals = category_totals(connection)
    assert totals[0]["category"] == "Travel"
    assert totals[0]["total_cents"] == 2000
    assert next(item for item in totals if item["category"] == "Food")["total_cents"] == 1500


def test_monthly_report(connection):
    add_expense(connection, "10.00", "Food", "2026-12-01")
    add_expense(connection, "20.00", "Travel", "2026-12-02")
    add_expense(connection, "99.00", "Other", "2026-11-01")
    report = monthly_report(connection, "2026-12")
    assert report["total_cents"] == 3000
    assert report["expense_count"] == 2
    assert report["month"] == "2026-12"


def test_connection_uses_sqlite_rows():
    conn = get_connection(":memory:")
    try:
        assert isinstance(conn, sqlite3.Connection)
        assert conn.execute("SELECT 1").fetchone()[0] == 1
    finally:
        conn.close()
