"""Business logic for creating and managing expenses."""

from __future__ import annotations

import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any


def amount_to_cents(value: str | int | float | Decimal) -> int:
    """Convert a positive currency amount to integer cents safely."""
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise ValueError("Amount must be a valid number.") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return int(amount * 100)


def validate_date(value: str) -> str:
    """Validate and return a date in YYYY-MM-DD format."""
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        raise ValueError("Date must use YYYY-MM-DD format.") from None


def add_expense(
    connection: sqlite3.Connection,
    amount: str | int | float | Decimal,
    category: str,
    expense_date: str | None = None,
    note: str = "",
) -> int:
    category = category.strip()
    if not category:
        raise ValueError("Category cannot be empty.")
    day = validate_date(expense_date or date.today().isoformat())
    cursor = connection.execute(
        "INSERT INTO expenses (amount_cents, category, expense_date, note) VALUES (?, ?, ?, ?)",
        (amount_to_cents(amount), category, day, note.strip()),
    )
    connection.commit()
    return int(cursor.lastrowid)


def list_expenses(
    connection: sqlite3.Connection,
    category: str | None = None,
    month: str | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT id, amount_cents, category, expense_date, note FROM expenses WHERE 1=1"
    parameters: list[Any] = []
    if category:
        query += " AND lower(category) = lower(?)"
        parameters.append(category.strip())
    if month:
        try:
            parsed_month = date.fromisoformat(month + "-01").strftime("%Y-%m")
        except ValueError:
            raise ValueError("Month must use YYYY-MM format.") from None
        query += " AND substr(expense_date, 1, 7) = ?"
        parameters.append(parsed_month)
    query += " ORDER BY expense_date DESC, id DESC"
    rows = connection.execute(query, parameters).fetchall()
    return [dict(row) for row in rows]


def update_expense(
    connection: sqlite3.Connection,
    expense_id: int,
    *,
    amount: str | int | float | Decimal | None = None,
    category: str | None = None,
    expense_date: str | None = None,
    note: str | None = None,
) -> bool:
    updates: list[str] = []
    parameters: list[Any] = []
    if amount is not None:
        updates.append("amount_cents = ?")
        parameters.append(amount_to_cents(amount))
    if category is not None:
        clean_category = category.strip()
        if not clean_category:
            raise ValueError("Category cannot be empty.")
        updates.append("category = ?")
        parameters.append(clean_category)
    if expense_date is not None:
        updates.append("expense_date = ?")
        parameters.append(validate_date(expense_date))
    if note is not None:
        updates.append("note = ?")
        parameters.append(note.strip())
    if not updates:
        raise ValueError("Provide at least one field to update.")
    parameters.append(expense_id)
    cursor = connection.execute(
        f"UPDATE expenses SET {', '.join(updates)} WHERE id = ?", parameters
    )
    connection.commit()
    return cursor.rowcount > 0


def delete_expense(connection: sqlite3.Connection, expense_id: int) -> bool:
    cursor = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    connection.commit()
    return cursor.rowcount > 0
