"""SQLite connection and schema management."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "expenses.db"


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Open a database connection and ensure the schema exists."""
    configured_path = db_path or os.environ.get("EXPENSE_DB_PATH") or DEFAULT_DB_PATH
    path = Path(configured_path).expanduser()
    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
            category TEXT NOT NULL CHECK (length(trim(category)) > 0),
            expense_date TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(expense_date)"
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses(category)"
    )
    connection.commit()
    return connection
