import db
import tools


def test_add_expense_ok(temp_db):
    result = tools.add_expense(50, "food", "2026-12-01", "lunch")
    assert result["status"] == "ok"


def test_add_negative_amount(temp_db):
    assert "error" in tools.add_expense(-5, "food")


def test_add_bad_category(temp_db):
    assert "error" in tools.add_expense(10, "pizza")


def test_add_bad_date(temp_db):
    assert "error" in tools.add_expense(10, "food", "2026-13-45")


def test_query_total(temp_db):
    tools.add_expense(10, "food", "2026-12-01")
    tools.add_expense(15, "food", "2026-12-02")
    result = tools.query_expenses(category="food")
    assert result["count"] == 2
    assert result["total"] == 25


def test_query_no_results(temp_db):
    result = tools.query_expenses(category="study")
    assert result["count"] == 0


def test_delete_does_not_delete(temp_db):
    new_id = tools.add_expense(10, "food")["id"]
    result = tools.delete_expense(new_id)
    assert result["status"] == "pending_confirmation"
    assert db.get_expense(new_id) is not None


def test_delete_missing(temp_db):
    assert "error" in tools.delete_expense(9999)