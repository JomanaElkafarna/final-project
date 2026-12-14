## Application tests (through the interface)

All nine cases were run on 2026-12-14 with the real LLM agent and the Streamlit interface.

| # | Type | Input | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|
| 1 | Normal | I spent 50 on food today | Agent calls `add_expense`, confirms it was saved, and the expense appears in the sidebar table | The agent confirmed that a 50 food expense for today was recorded, and a new row (50, food, 2026-12-14) appeared in the sidebar table | Pass | evidence/app_01_add.JPG |
| 2 | Normal | How much did I spend on food? | Agent calls `query_expenses`; the total matches the database | The agent listed 4 food entries with a total of 175.00 (50 + 50 + 50 + 25), which matches the sidebar table | Pass | evidence/app_02_query.JPG |
| 3 | Normal | Arabic sentence: I spent 20 on transport yesterday | Agent records 20 under transport with yesterday's date | The agent recorded 20 under transport with the date 2026-12-13 (yesterday), as a new row with id 10 | Pass | evidence/app_03_arabic.JPG |
| 4 | Approval | delete 7, then Confirm | Confirm and Cancel buttons appear; the expense is deleted only after Confirm | The agent asked for confirmation and the buttons appeared. After Confirm the interface showed "Deleted expense #7." and the row disappeared from the table | Pass | evidence/app_04_delete_confirm.JPG, evidence/app_04b_after_delete.JPG |
| 5 | Approval | delete 8, then Cancel | Nothing is deleted; the expense stays in the table | After Cancel the interface showed "Cancelled. Nothing was deleted." and expense 8 stayed in the table | Pass | evidence/app_05_delete_cancel.JPG |
| 6 | Failure | How much did I spend on food in January 2020? | Agent says no expenses were found and does not invent numbers | The agent said it could not find any food expenses for January 2020 and did not invent numbers | Pass | evidence/app_06_no_results.JPG |
| 7 | Failure | I spent some money | Agent asks for the amount; nothing is saved | The agent asked for the amount, the category and the date, and nothing was added to the table | Pass | evidence/app_07_missing_amount.JPG |
| 8 | Failure | Wrong API key in `.env` | Clear error message; the app keeps running | The app showed "LLM request failed (HTTP 401). Check your LLM_API_KEY, LLM_MODEL, or connection and try again." and kept running | Pass | evidence/app_08_bad_key.JPG |
| 9 | Failure | delete 9999 | Error message that the id does not exist; no confirmation buttons | The agent said it could not find any expense with ID 9999 | Pass | evidence/app_09_delete_missing.JPG |