"""Aggregation and reporting helpers."""

from __future__ import annotations

import sqlite3
from datetime import date
from typing import Any


def category_totals(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT category, SUM(amount_cents) AS total_cents, COUNT(*) AS expense_count
        FROM expenses
        GROUP BY category
        ORDER BY total_cents DESC, category COLLATE NOCASE
        """
    ).fetchall()
    return [dict(row) for row in rows]


def monthly_report(connection: sqlite3.Connection, month: str) -> dict[str, Any]:
    try:
        normalized_month = date.fromisoformat(month + "-01").strftime("%Y-%m")
    except ValueError:
        raise ValueError("Month must use YYYY-MM format.") from None
    rows = connection.execute(
        """
        SELECT category, SUM(amount_cents) AS total_cents, COUNT(*) AS expense_count
        FROM expenses
        WHERE substr(expense_date, 1, 7) = ?
        GROUP BY category
        ORDER BY total_cents DESC, category COLLATE NOCASE
        """,
        (normalized_month,),
    ).fetchall()
    categories = [dict(row) for row in rows]
    return {
        "month": normalized_month,
        "total_cents": sum(item["total_cents"] for item in categories),
        "expense_count": sum(item["expense_count"] for item in categories),
        "categories": categories,
    }
