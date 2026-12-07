import math
from datetime import date as _date, datetime

import db

CATEGORIES = ["food", "transport", "study", "bills", "entertainment", "other"]


def _valid_date(text):
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def add_expense(amount, category, date=None, note=""):
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        return {"error": "amount must be a number"}
    if not math.isfinite(amount) or amount <= 0:
        return {"error": "amount must be a positive number"}

    category = str(category).strip().lower()
    if category not in CATEGORIES:
        return {"error": f"category must be one of {CATEGORIES}"}

    date = date or _date.today().isoformat()
    if not _valid_date(date):
        return {"error": "date must be in the format YYYY-MM-DD"}

    new_id = db.insert_expense(amount, category, date, note or "")
    return {"status": "ok", "id": new_id}


def query_expenses(category=None, from_date=None, to_date=None):
    if category:
        category = str(category).strip().lower()
        if category not in CATEGORIES:
            return {"error": f"category must be one of {CATEGORIES}"}
    for d in (from_date, to_date):
        if d and not _valid_date(d):
            return {"error": "dates must be in the format YYYY-MM-DD"}

    rows = db.select_expenses(category, from_date, to_date)
    if not rows:
        return {"count": 0, "total": 0, "items": [], "message": "No expenses found."}
    return {
        "count": len(rows),
        "total": round(sum(r["amount"] for r in rows), 2),
        "items": rows,
    }


def delete_expense(expense_id):
    try:
        expense_id = int(expense_id)
    except (ValueError, TypeError):
        return {"error": "expense_id must be a whole number"}
    expense = db.get_expense(expense_id)
    if expense is None:
        return {"error": f"No expense with id {expense_id}"}
    # IMPORTANT: this does NOT delete. The user must confirm in the interface.
    return {"status": "pending_confirmation", "id": expense_id, "expense": expense}