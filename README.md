# Expense Management System - ExpenseFlow

ExpenseFlow is a lightweight expense tracking app with a vanilla HTML/CSS/JavaScript frontend and a FastAPI backend. It supports account signup/login, protected expense management, category dropdowns, and analytics charts backed by MySQL.

## Features

- User signup and login with hashed passwords.
- Session-based bearer token auth for protected API routes.
- Add or update daily expense entries.
- View existing expenses by selected date.
- Analyze expenses by category and by month with Chart.js.
- Light/dark theme toggle on the dashboard.
- MySQL persistence for users, categories, and expenses.

## Dashboard Preview

| Manage Expenses |
| :---: |
| ![Add and Update](images/Add_and_Update.png) |

| Monthly Trends | Category Analytics |
| :---: | :---: |
| ![Analytics by Months](images/Analytics_by_months.png) | ![Analytics by Categories](images/Analytics_by_categories.png) |

## Tech Stack

| Component | Technology |
| :--- | :--- |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Backend | FastAPI, Pydantic |
| Database | MySQL |
| Server | Uvicorn |
| Tests | Pytest |

## Project Structure

```text
Expense_Management/
|-- backend/
|   |-- db_helper.py
|   |-- logging_setup.py
|   `-- server.py
|-- database/
|   |-- expense_db_creation.sql
|   `-- migrate_schema.sql
|-- frontend/
|   |-- index.html
|   |-- main.js
|   `-- style.css
|-- images/
|-- tests/
|-- Requirements.txt
|-- serve_frontend.py
`-- README.md
```

## Getting Started

### Prerequisites

- Python 3.9+
- MySQL Server
- pip

### 1. Install dependencies

```bash
python -m venv venv
venv\Scripts\activate
pip install -r Requirements.txt
```

### 2. Configure the database

1. Open your MySQL client.
2. Run `database/expense_db_creation.sql` if you are creating the database from scratch.
3. Run `database/migrate_schema.sql` to add the current category-based expense schema and the `users` table used by login/signup.
4. If your MySQL credentials are different, update them in `backend/db_helper.py`.

The default database connection is:

```text
host: localhost
user: root
password: password
database: expense_manager
```

## Running the App

### Start the backend

```bash
uvicorn backend.server:app --reload --host 127.0.0.1 --port 8001
```

The API runs at:

```text
http://127.0.0.1:8000
```

API docs are available at:

```text
http://127.0.0.1:8000/docs
```

### Start the frontend

Use the included frontend server:

```bash
python serve_frontend.py
```

Or serve the `frontend` folder directly:

```bash
python -m http.server 5174 --directory frontend
```

Then open:

```text
http://localhost:5174/index.html
```

## Authentication Flow

The frontend starts on the login/signup screen. After login, it stores the returned bearer token in `localStorage` and sends it with protected API requests.

Auth endpoints:

```text
POST /auth/signup
POST /auth/login
GET  /auth/me
POST /auth/logout
```

Protected endpoints include:

```text
GET  /categories
GET  /expenses/{expense_date}
POST /expenses/{expense_date}
POST /analytic/category/
POST /analytic/month/
```

## Running Tests

```bash
pytest tests/
```

## Notes

- The frontend API URL is configured in `frontend/main.js` as `http://127.0.0.1:8000`.
- Login sessions are stored in memory by the FastAPI process, so restarting the backend signs users out.
- Passwords are stored as salted PBKDF2 hashes in the `users` table.
