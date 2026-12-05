"""Command-line interface for the expense tracker."""

from __future__ import annotations

import argparse
from decimal import Decimal

from expense_tracker.database import get_connection
from expense_tracker.expenses import (
    add_expense,
    delete_expense,
    list_expenses,
    update_expense,
)
from expense_tracker.reports import category_totals, monthly_report


def money(cents: int) -> str:
    return f"{Decimal(cents) / 100:.2f}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track personal expenses in SQLite.")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="Add a new expense")
    add.add_argument("--amount", required=True, help="Amount, for example 12.50")
    add.add_argument("--category", required=True, help="Expense category")
    add.add_argument("--date", dest="expense_date", help="Date in YYYY-MM-DD format")
    add.add_argument("--note", default="", help="Optional note")

    listing = commands.add_parser("list", help="List expenses")
    listing.add_argument("--category", help="Filter by category")
    listing.add_argument("--month", help="Filter by month (YYYY-MM)")

    edit = commands.add_parser("edit", help="Update an expense")
    edit.add_argument("id", type=int, help="Expense ID")
    edit.add_argument("--amount")
    edit.add_argument("--category")
    edit.add_argument("--date", dest="expense_date")
    edit.add_argument("--note")

    delete = commands.add_parser("delete", help="Delete an expense")
    delete.add_argument("id", type=int, help="Expense ID")

    commands.add_parser("summary", help="Show totals grouped by category")
    report = commands.add_parser("report", help="Show a monthly report")
    report.add_argument("month", help="Month in YYYY-MM format")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    connection = get_connection()
    try:
        if args.command == "add":
            expense_id = add_expense(
                connection, args.amount, args.category, args.expense_date, args.note
            )
            print(f"Added expense #{expense_id}.")
        elif args.command == "list":
            expenses = list_expenses(connection, args.category, args.month)
            if not expenses:
                print("No expenses found.")
            for item in expenses:
                note = f" — {item['note']}" if item["note"] else ""
                print(
                    f"#{item['id']} | {item['expense_date']} | {item['category']} | "
                    f"{money(item['amount_cents'])}{note}"
                )
        elif args.command == "edit":
            changed = update_expense(
                connection,
                args.id,
                amount=args.amount,
                category=args.category,
                expense_date=args.expense_date,
                note=args.note,
            )
            print("Expense updated." if changed else "Expense not found.")
        elif args.command == "delete":
            deleted = delete_expense(connection, args.id)
            print("Expense deleted." if deleted else "Expense not found.")
        elif args.command == "summary":
            totals = category_totals(connection)
            if not totals:
                print("No expenses recorded yet.")
            for item in totals:
                print(
                    f"{item['category']}: {money(item['total_cents'])} "
                    f"({item['expense_count']} expenses)"
                )
        elif args.command == "report":
            report_data = monthly_report(connection, args.month)
            print(
                f"Report for {report_data['month']}: "
                f"{money(report_data['total_cents'])} across "
                f"{report_data['expense_count']} expenses"
            )
            for item in report_data["categories"]:
                print(f"  {item['category']}: {money(item['total_cents'])}")
        return 0
    except ValueError as error:
        parser.error(str(error))
    finally:
        connection.close()
    return 2


if __name__ == "__main__":
    raise SystemExit(run())
