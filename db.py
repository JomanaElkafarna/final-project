import sqlite3

DB_PATH = "expenses.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT DEFAULT ''
        )"""
    )
    conn.commit()
    conn.close()


def insert_expense(amount, category, date, note=""):
    conn = _connect()
    cur = conn.execute(
        "INSERT INTO expenses (amount, category, date, note) VALUES (?, ?, ?, ?)",
        (amount, category, date, note),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def select_expenses(category=None, from_date=None, to_date=None):
    sql = "SELECT * FROM expenses WHERE 1=1"
    args = []
    if category:
        sql += " AND category = ?"
        args.append(category)
    if from_date:
        sql += " AND date >= ?"
        args.append(from_date)
    if to_date:
        sql += " AND date <= ?"
        args.append(to_date)
    sql += " ORDER BY date DESC"
    conn = _connect()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_expense(expense_id):
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM expenses WHERE id = ?", (expense_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def remove_expense(expense_id):
    conn = _connect()
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted