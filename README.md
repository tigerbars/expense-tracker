# Expense Tracker CLI

A command-line expense tracker built with Python and SQLite. It lets you record, edit, delete, and review expenses, with category and monthly summaries.

## Features

- Add expenses with an amount, category, date, and optional note
- List expenses, optionally filtered by category or month
- Edit and delete expenses by ID
- View totals by category
- Generate a monthly spending report
- Store data locally in SQLite (no external database service required)
- Automated tests with pytest

## Requirements

- Python 3.10 or newer
- pip

## Setup

```bash
git clone https://github.com/tigerbars/expense-tracker.git
cd expense-tracker
python -m venv .venv
```

Activate the virtual environment:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install the development dependency:

```bash
python -m pip install -r requirements.txt
```

## Usage

The database file is created automatically at `data/expenses.db` the first time you run a command. You can override this location with the `EXPENSE_DB_PATH` environment variable.

Add an expense:

```bash
python -m expense_tracker.main add --amount 18.50 --category Food --date 2026-12-06 --note "Lunch"
```

List all expenses:

```bash
python -m expense_tracker.main list
```

Filter by category or month:

```bash
python -m expense_tracker.main list --category Food
python -m expense_tracker.main list --month 2026-12
```

Edit an expense:

```bash
python -m expense_tracker.main edit 1 --amount 21.00 --note "Lunch with a drink"
```

Delete an expense:

```bash
python -m expense_tracker.main delete 1
```

Show category totals:

```bash
python -m expense_tracker.main summary
```

Show a monthly report:

```bash
python -m expense_tracker.main report 2026-12
```

See all commands and options:

```bash
python -m expense_tracker.main --help
python -m expense_tracker.main add --help
```

## Run tests

```bash
pytest
```

## Project structure

```text
expense-tracker/
├── expense_tracker/
│   ├── __init__.py
│   ├── database.py
│   ├── expenses.py
│   ├── reports.py
│   └── main.py
├── tests/
│   └── test_expenses.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Design notes

- The CLI, business logic, reporting, and database access are kept in separate modules.
- SQL statements use parameters rather than string interpolation.
- Amounts are stored as integer cents to avoid floating-point rounding errors.
- Tests use temporary SQLite databases so they do not touch your personal expense data.

## Future improvements

Possible next steps include CSV export, recurring expenses, budget limits, and a richer interactive interface.

## License

This project is provided under the MIT License. See [LICENSE](LICENSE).
