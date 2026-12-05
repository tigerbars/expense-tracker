# Expense Tracker Pro

A Python expense-management product with a command-line interface and a documented REST API. Built with FastAPI, SQLite, Pydantic validation, automated tests, and continuous integration.

> **Project status:** The original CLI remains available. A REST API, API integration tests, packaging metadata, and GitHub Actions CI have been added. Run the setup and test commands below locally before describing the project as verified.

## Product capabilities

### Expense management
- Create, read, update, and delete expenses
- Store currency as integer cents to avoid floating-point errors
- Validate positive amounts, categories, dates, and note lengths
- Filter expenses by category and calendar month
- Persist records in SQLite

### Reporting and export
- Category spending totals and expense counts
- Monthly spending reports
- CSV export for spreadsheet analysis

### Developer experience
- FastAPI with automatically generated OpenAPI documentation
- Pydantic request validation
- pytest unit and API integration tests
- GitHub Actions test workflow for Python 3.11, 3.12, and 3.13
- Configurable database path using `EXPENSE_DB_PATH`

## Technology stack

| Area | Technology |
|---|---|
| Language | Python 3.11+ |
| REST API | FastAPI |
| Validation | Pydantic |
| Database | SQLite |
| CLI | argparse |
| Testing | pytest, FastAPI TestClient, HTTPX |
| CI | GitHub Actions |
| API server | Uvicorn |

## Quick start

### 1. Clone and create a virtual environment

```powershell
git clone https://github.com/tigerbars/expense-tracker.git
cd expense-tracker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation scripts, run this in the current PowerShell window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Run the automated test suite

```powershell
python -m pytest -v
```

### 4. Start the REST API

```powershell
python -m uvicorn expense_tracker.api:app --reload
```

Open:
- API documentation: http://127.0.0.1:8000/docs
- Alternative API docs: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health

The SQLite database is created automatically at `data/expenses.db`. To use another location, set `EXPENSE_DB_PATH` before starting the app.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service health |
| POST | `/expenses` | Create an expense |
| GET | `/expenses` | List expenses; optional `category` and `month` filters |
| GET | `/expenses/{id}` | Retrieve one expense |
| PATCH | `/expenses/{id}` | Update supplied fields |
| DELETE | `/expenses/{id}` | Delete an expense |
| GET | `/expenses/export.csv` | Download all expenses as CSV |
| GET | `/analytics/categories` | Totals grouped by category |
| GET | `/analytics/monthly/{YYYY-MM}` | Monthly report |

### Example: create an expense

```powershell
curl.exe -X POST http://127.0.0.1:8000/expenses `
  -H "Content-Type: application/json" `
  -d "{\"amount\":\"18.50\",\"category\":\"Food\",\"expense_date\":\"2026-12-06\",\"note\":\"Lunch\"}"
```

### Example: filter expenses

```powershell
curl.exe "http://127.0.0.1:8000/expenses?category=Food&month=2026-12"
```

### Example: monthly analytics

```powershell
curl.exe http://127.0.0.1:8000/analytics/monthly/2026-12
```

### Example: CSV export

Open http://127.0.0.1:8000/expenses/export.csv in your browser.

## CLI usage

The original command-line interface is retained:

```powershell
# Add an expense
python -m expense_tracker.main add --amount 18.50 --category Food --date 2026-12-06 --note "Lunch"

# List and filter
python -m expense_tracker.main list
python -m expense_tracker.main list --category Food
python -m expense_tracker.main list --month 2026-12

# Edit and delete
python -m expense_tracker.main edit 1 --amount 21.00 --note "Lunch with a drink"
python -m expense_tracker.main delete 1

# Reports
python -m expense_tracker.main summary
python -m expense_tracker.main report 2026-12
```

## Project structure

```text
expense-tracker/
├── .github/
│   └── workflows/
│       └── ci.yml
├── expense_tracker/
│   ├── __init__.py
│   ├── api.py
│   ├── database.py
│   ├── expenses.py
│   ├── main.py
│   └── reports.py
├── tests/
│   ├── test_api.py
│   └── test_expenses.py
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Design decisions

- **Integer currency storage:** amounts are represented as integer cents, not binary floating-point values.
- **Parameterized SQL:** database values are passed as parameters rather than interpolated into SQL.
- **Separation of concerns:** database access, business rules, reporting, CLI, and HTTP API are separate modules.
- **Request validation:** API payloads are validated before reaching the business layer.
- **Isolated tests:** tests use temporary or in-memory databases instead of personal expense records.
- **Configurable persistence:** the database path can be changed without modifying source code.

## Scope and production considerations

This is a single-user portfolio application, not a hosted multi-tenant financial service. Before exposing it publicly or using it with real customer data, add authentication and authorization, per-user data isolation, rate limiting, managed database backups, structured observability, deployment secrets management, and a security review. Do not put real financial records or credentials in the public repository.

## License

MIT. See [LICENSE](LICENSE).
