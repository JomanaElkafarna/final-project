# Limitations

- **One user and one currency.** The database has a single `expenses` table with no user accounts and no currency field.
- **Fixed categories.** Only six categories are allowed (food, transport, study, bills, entertainment, other). Anything else is mapped by the LLM or rejected by the tools.
- **No edit.** An expense can only be added or deleted. To correct one, delete it and add it again.
- **Amounts stored as decimals.** Amounts use floating point numbers. For real money, whole numbers of the smallest unit would be more exact.
- **Dates depend on the LLM.** Relative dates such as "yesterday" or "this month" are converted by the LLM, so they can be wrong if the model misunderstands them.
- **Answers depend on the model.** The tool choice can vary between runs and between models, so results are not always identical.
- **No login or encryption.** Anyone who can open the app can see and delete all expenses.
- **Needs internet and an API key.** Without them the agent cannot run (the app shows an error message and keeps running).
- **Small scale.** SQLite and one connection per call are fine for a personal demo, not for many users at once.