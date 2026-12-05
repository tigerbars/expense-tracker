"""FastAPI application exposing the expense tracker as a REST API."""

from __future__ import annotations

import csv
import io
from datetime import date
from decimal import Decimal
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field

from expense_tracker.database import get_connection
from expense_tracker.expenses import (
    add_expense,
    delete_expense,
    list_expenses,
    update_expense,
)
from expense_tracker.reports import category_totals, monthly_report

app = FastAPI(
    title="Expense Tracker API",
    description=(
        "A small, production-minded expense management API with SQLite persistence, "
        "validated inputs, reporting, and CSV export."
    ),
    version="1.0.0",
)


def database() -> Generator:
    """Provide one database connection per request."""
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()


class ExpenseCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category: str = Field(min_length=1, max_length=80)
    expense_date: date | None = None
    note: str = Field(default="", max_length=500)


class ExpenseUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    expense_date: date | None = None
    note: str | None = Field(default=None, max_length=500)


class ExpenseOut(BaseModel):
    id: int
    amount_cents: int
    category: str
    expense_date: str
    note: str


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/expenses", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED, tags=["expenses"])
def create_expense(payload: ExpenseCreate, connection=Depends(database)):
    try:
        expense_id = add_expense(
            connection,
            str(payload.amount),
            payload.category,
            payload.expense_date.isoformat() if payload.expense_date else None,
            payload.note,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    row = connection.execute(
        "SELECT id, amount_cents, category, expense_date, note FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    return dict(row)


@app.get("/expenses", response_model=list[ExpenseOut], tags=["expenses"])
def get_expenses(
    category: str | None = Query(default=None, max_length=80),
    month: str | None = Query(default=None, pattern=r"^\d{4}-\d{2}$"),
    connection=Depends(database),
):
    try:
        return list_expenses(connection, category=category, month=month)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/expenses/export.csv", tags=["expenses"])
def export_expenses(connection=Depends(database)):
    rows = list_expenses(connection)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "date", "category", "amount", "note"])
    for row in rows:
        writer.writerow([
            row["id"],
            row["expense_date"],
            row["category"],
            f'{Decimal(row["amount_cents"]) / 100:.2f}',
            row["note"],
        ])
    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="expenses.csv"'},
    )


@app.get("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
def get_expense(expense_id: int, connection=Depends(database)):
    row = connection.execute(
        "SELECT id, amount_cents, category, expense_date, note FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    return dict(row)


@app.patch("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
def patch_expense(expense_id: int, payload: ExpenseUpdate, connection=Depends(database)):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    if "expense_date" in changes and changes["expense_date"] is not None:
        changes["expense_date"] = changes["expense_date"].isoformat()
    if "amount" in changes and changes["amount"] is not None:
        changes["amount"] = str(changes["amount"])
    try:
        changed = update_expense(connection, expense_id, **changes)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if not changed:
        raise HTTPException(status_code=404, detail="Expense not found.")
    return get_expense(expense_id, connection)


@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["expenses"])
def remove_expense(expense_id: int, connection=Depends(database)):
    if not delete_expense(connection, expense_id):
        raise HTTPException(status_code=404, detail="Expense not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/analytics/categories", tags=["analytics"])
def get_category_analytics(connection=Depends(database)):
    return category_totals(connection)


@app.get("/analytics/monthly/{month}", tags=["analytics"])
def get_monthly_analytics(
    month: str,
    connection=Depends(database),
):
    try:
        return monthly_report(connection, month)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
