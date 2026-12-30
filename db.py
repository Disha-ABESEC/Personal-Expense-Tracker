"""Database and authentication helpers for FinTrack.

Preserves backward compatibility with the existing expenses.db schema and data.
"""

import hashlib
import secrets
import sqlite3
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd

DB_PATH = Path(__file__).parent / "expenses.db"


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection to expenses.db."""
    return sqlite3.connect(str(DB_PATH), check_same_thread=False)


def init_db(conn: sqlite3.Connection) -> None:
    """Initialize tables and apply backward-compatible migrations without data loss."""
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
        """
    )

    # Ensure user_id exists on expenses
    cursor.execute("PRAGMA table_info(expenses)")
    expense_columns = [col[1] for col in cursor.fetchall()]
    if "user_id" not in expense_columns:
        cursor.execute("ALTER TABLE expenses ADD COLUMN user_id INTEGER")

    # Ensure user_id exists on budgets with composite primary key (month, user_id)
    cursor.execute("PRAGMA table_info(budgets)")
    budget_columns = [col[1] for col in cursor.fetchall()]
    if "user_id" not in budget_columns:
        cursor.execute(
            """
            CREATE TABLE budgets_new (
                month TEXT,
                amount REAL,
                user_id INTEGER,
                PRIMARY KEY (month, user_id)
            )
            """
        )
        cursor.execute(
            """
            INSERT INTO budgets_new (month, amount, user_id)
            SELECT month, amount, NULL FROM budgets
            """
        )
        cursor.execute("DROP TABLE budgets")
        cursor.execute("ALTER TABLE budgets_new RENAME TO budgets")

    conn.commit()


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte hex salt."""
    salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored_password: str) -> bool:
    """Verify a plaintext password against a stored salt:hash string."""
    if not stored_password or ":" not in stored_password:
        return False
    salt, hashed = stored_password.split(":", 1)
    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return secrets.compare_digest(new_hash, hashed)


def authenticate_user(
    conn: sqlite3.Connection, username: str, password: str
) -> Optional[Tuple[int, str]]:
    """Return (user_id, username) if credentials are valid, else None."""
    clean_username = username.strip()
    if not clean_username or not password:
        return None
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, password FROM users WHERE username = ?",
        (clean_username,),
    )
    user = cursor.fetchone()
    if user and verify_password(password, user[2]):
        return (user[0], user[1])
    return None


def register_user(
    conn: sqlite3.Connection, username: str, password: str
) -> Tuple[bool, str]:
    """Create a new user account. Returns (success, message)."""
    clean_username = username.strip()
    if not clean_username or not password:
        return False, "Please fill in all required fields."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (clean_username, hash_password(password)),
        )
        conn.commit()

        new_user_id = cursor.lastrowid
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]

        # Preserve legacy single-user migration behavior if this is the first user
        if user_count == 1:
            cursor.execute(
                "UPDATE expenses SET user_id = ? WHERE user_id IS NULL",
                (new_user_id,),
            )
            cursor.execute(
                "UPDATE budgets SET user_id = ? WHERE user_id IS NULL",
                (new_user_id,),
            )
            conn.commit()

        return True, "Account created successfully! You can now sign in."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose another."


def get_user_expenses(conn: sqlite3.Connection, user_id: int) -> pd.DataFrame:
    """Fetch all expenses belonging to the given user, ordered newest first."""
    return pd.read_sql_query(
        """
        SELECT id, date, category, amount, description, user_id
        FROM expenses
        WHERE user_id = ?
        ORDER BY date DESC, id DESC
        """,
        conn,
        params=(user_id,),
    )


def add_expense(
    conn: sqlite3.Connection,
    user_id: int,
    date_str: str,
    category: str,
    amount: float,
    description: str,
) -> None:
    """Insert a new expense record for the given user."""
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO expenses (date, category, amount, description, user_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (date_str, category, float(amount), description.strip(), user_id),
    )
    conn.commit()


def update_expense(
    conn: sqlite3.Connection,
    expense_id: int,
    user_id: int,
    date_str: str,
    category: str,
    amount: float,
    description: str,
) -> bool:
    """Update an expense owned by user_id. Returns True if a row was updated."""
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE expenses
        SET date = ?, category = ?, amount = ?, description = ?
        WHERE id = ? AND user_id = ?
        """,
        (date_str, category, float(amount), description.strip(), expense_id, user_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_expense(
    conn: sqlite3.Connection, expense_id: int, user_id: int
) -> bool:
    """Delete an expense owned by user_id. Returns True if a row was deleted."""
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def get_monthly_budget(
    conn: sqlite3.Connection, month: str, user_id: int
) -> Optional[float]:
    """Return the saved monthly budget amount for user_id, or None if not set."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT amount FROM budgets WHERE month = ? AND user_id = ?",
        (month, user_id),
    )
    row = cursor.fetchone()
    return float(row[0]) if row else None


def save_monthly_budget(
    conn: sqlite3.Connection, month: str, amount: float, user_id: int
) -> None:
    """Insert or update the monthly budget for user_id."""
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT OR REPLACE INTO budgets (month, amount, user_id)
        VALUES (?, ?, ?)
        """,
        (month, float(amount), user_id),
    )
    conn.commit()


def get_monthly_spent(
    conn: sqlite3.Connection, month: str, user_id: int
) -> float:
    """Calculate total spending for a YYYY-MM month for user_id."""
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE substr(date, 1, 7) = ? AND user_id = ?
        """,
        (month, user_id),
    )
    row = cursor.fetchone()
    return float(row[0]) if row and row[0] is not None else 0.0
