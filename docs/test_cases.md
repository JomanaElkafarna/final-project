# Test cases

## Automated tests (pytest)

Run with `pytest -v`. Result: **12 passed**.

- `tests/test_db.py`: 4 tests (insert and get, filter by category and dates, remove, remove a missing id).
- `tests/test_tools.py`: 8 tests (valid add, negative amount, unknown category, invalid date, query total, query with no results, delete only asks for confirmation, delete a missing id).

Evidence: `evidence/pytest_test_db_4_passed.jpg`, `evidence/pytest_12_passed.jpg`

Failure cases covered here: negative amount, unknown category, invalid date, query with no results, delete a missing id.

## Application tests (through the interface)

| # | Type | Input | Expected result | Actual result | Evidence |
|---|---|---|---|---|---|
| 1 | Normal | I spent 50 on food today | Agent calls `add_expense`, confirms it was saved, and the expense appears in the sidebar table | TBD | evidence/app_01_add.png |
| 2 | Normal | How much did I spend on food? | Agent calls `query_expenses`; the total matches the database | TBD | evidence/app_02_query.png |
| 3 | Normal | Arabic sentence: I spent 20 on transport yesterday | Agent records 20 under transport with yesterday's date | TBD | evidence/app_03_arabic.png |
| 4 | Approval | delete 1, then Confirm | Confirm and Cancel buttons appear; the expense is deleted only after Confirm | TBD | evidence/app_04_delete_confirm.png |
| 5 | Approval | delete 1, then Cancel | Nothing is deleted; the expense stays in the table | TBD | evidence/app_05_delete_cancel.png |
| 6 | Failure | How much did I spend on food in January 2020? | Agent says no expenses were found and does not invent numbers | TBD | evidence/app_06_no_results.png |
| 7 | Failure | I spent some money | Agent asks for the amount; nothing is saved | TBD | evidence/app_07_missing_amount.png |
| 8 | Failure | Wrong API key in `.env` | Clear error message; the app keeps running | TBD | evidence/app_08_bad_key.png |
| 9 | Failure | delete 9999 | Error message that the id does not exist; no confirmation buttons | TBD | evidence/app_09_delete_missing.png |