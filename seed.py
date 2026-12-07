import db

db.init_db()

samples = [
    (30, "food", "2026-12-01", "lunch"),
    (12, "transport", "2026-12-01", "bus"),
    (200, "bills", "2026-12-02", "internet"),
    (45, "study", "2026-12-03", "printing"),
    (60, "entertainment", "2026-12-04", "cinema"),
    (25, "food", "2026-12-05", "dinner"),
]

for amount, category, date, note in samples:
    db.insert_expense(amount, category, date, note)

print("Added", len(samples), "sample expenses.")
