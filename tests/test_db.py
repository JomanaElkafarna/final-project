import db


def test_insert_and_get(temp_db):
    new_id = db.insert_expense(50, "food", "2026-12-01", "lunch")
    row = db.get_expense(new_id)
    assert row["amount"] == 50
    assert row["category"] == "food"


def test_select_by_category_and_dates(temp_db):
    db.insert_expense(10, "food", "2026-12-01")
    db.insert_expense(20, "transport", "2026-12-02")
    db.insert_expense(30, "food", "2026-12-10")
    assert len(db.select_expenses(category="food")) == 2
    rows = db.select_expenses(from_date="2026-12-02", to_date="2026-12-09")
    assert len(rows) == 1 and rows[0]["category"] == "transport"


def test_remove(temp_db):
    new_id = db.insert_expense(5, "food", "2026-12-01")
    assert db.remove_expense(new_id) is True
    assert db.get_expense(new_id) is None


def test_remove_missing_returns_false(temp_db):
    assert db.remove_expense(9999) is False