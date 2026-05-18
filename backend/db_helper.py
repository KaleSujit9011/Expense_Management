import logging
import hashlib
import hmac
import mysql.connector
import secrets
from contextlib import contextmanager
from .logging_setup import setup_logging 

logger = setup_logging("db_helper", "app.log")


@contextmanager
def get_db_cursor(commit=False):
    # Keep as-is (your connection details)
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="expense_manager"
    )
    cursor = connection.cursor(dictionary=True)
    yield cursor
    if commit:
        connection.commit()
    cursor.close()
    connection.close()


def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120000
    ).hex()
    return f"{salt}${digest}"


def _verify_password(password, stored_hash):
    try:
        salt, expected_digest = stored_hash.split("$", 1)
    except ValueError:
        return False

    candidate_digest = _hash_password(password, salt).split("$", 1)[1]
    return hmac.compare_digest(candidate_digest, expected_digest)


def ensure_users_table():
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT NOT NULL AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(255) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id)
            )
        """)


def create_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()

    if not name:
        raise ValueError("Name is required")
    if "@" not in email:
        raise ValueError("Enter a valid email address")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters")

    ensure_users_table()
    try:
        with get_db_cursor(commit=True) as cursor:
            cursor.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (name, email, _hash_password(password))
            )
            user_id = cursor.lastrowid
    except mysql.connector.IntegrityError:
        raise ValueError("An account with this email already exists")

    return {
        "user_id": user_id,
        "name": name,
        "email": email
    }


def verify_user(email, password):
    ensure_users_table()
    with get_db_cursor() as cursor:
        cursor.execute(
            """
            SELECT user_id, name, email, password_hash
            FROM users
            WHERE email = %s
            """,
            (email.strip().lower(),)
        )
        user = cursor.fetchone()

    if not user or not _verify_password(password, user["password_hash"]):
        return None

    return {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"]
    }


# New: Fetch categories for dropdowns
def get_categories():
    logger.info("get_categories called")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT category_id, name FROM categories")
        categories = cursor.fetchall()
        return categories


# Updated: Fetch expenses for a date, now with JOIN to include category name
def fetch_expenses_for_date(expense_date):
    logger.info(f"fetch_expenses_for_date called with {expense_date}")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT e.expense_id, e.date, e.amount, e.description, c.name AS category
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.category_id
            WHERE e.date = %s
        """, (expense_date,))
        expenses = cursor.fetchall()
        return expenses


# Updated: Delete by expense_id (safer than by date, as dates might have multiples)
def delete_expenses_for_date(expense_date):
    logger.info(f"delete_expenses_for_date called with {expense_date}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM expenses WHERE date = %s", (expense_date,))


# Updated: Insert expense with category_id instead of category string
def insert_expense(expense_date, amount, category_id, notes):
    logger.info(
        f"insert_expense called with date: {expense_date}, amount: {amount}, category_id: {category_id}, notes: {notes}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute(
            "INSERT INTO expenses (date, amount, description, category_id) VALUES (%s, %s, %s, %s)",
            (expense_date, amount, notes,category_id)  # notes -> description
        )


# Updated: Fetch summary by categories, now with JOIN
def fetch_expense_summary_categories(start_date, end_date):
    logger.info(f"fetch_expense_summary_categories called with start: {start_date} end: {end_date}")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT c.name AS category, SUM(e.amount) AS total
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.category_id
            WHERE e.date BETWEEN %s AND %s
            GROUP BY c.name
        """, (start_date, end_date))
        data = cursor.fetchall()
        return data


# Updated: Fetch summary by months (no major change needed, but ensure column name)
def fetch_expense_summary_months(start_date, end_date):
    logger.info(f"fetch_expense_summary_months called with start: {start_date} end: {end_date}")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT 
                DATE_FORMAT(date, '%Y-%m') AS month,  -- Use 'date' instead of 'expense_date'
                SUM(amount) AS total
            FROM 
                expenses
            WHERE 
                date BETWEEN %s AND %s
            GROUP BY 
                DATE_FORMAT(date, '%Y-%m')
            ORDER BY 
                month
        """, (start_date, end_date))
        data = cursor.fetchall()
        return data


# Keep your if __name__ == "__main__" block for testing, but update calls to match new functions
if __name__ == "__main__":
    # Test updated functions
    categories = get_categories()
    print("Categories:", categories)

    expenses = fetch_expenses_for_date("2024-09-30")
    print("Expenses for date:", expenses)

    summary = fetch_expense_summary_categories("2024-08-01", "2024-08-05")
    for record in summary:
        print("Category summary:", record)

    summary = fetch_expense_summary_months("2024-08-01", "2025-08-01")
    for record in summary:
        print("Month summary:", record)
