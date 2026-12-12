# Architecture

```mermaid
flowchart LR
    U["User"] --> UI["Streamlit interface (app.py)"]
    UI -->|"message and history"| A["Agent loop (agent.py)"]
    A <-->|"messages and tool descriptions"| L["LLM API"]
    A -->|"tool call"| T{"Tools (tools.py)"}
    T --> AE["add_expense"]
    T --> QE["query_expenses"]
    T --> DE["delete_expense"]
    AE --> DB[("SQLite database (db.py)")]
    QE --> DB
    DE -->|"pending confirmation"| UI
    UI -->|"Confirm button"| DB
    A -->|"final text"| UI
```

## How one request flows

1. The user types a message in the Streamlit interface.
2. The interface sends the message and the previous messages to the agent loop.
3. The agent loop sends them to the LLM together with the descriptions of the three tools.
4. The LLM answers with text or with a tool call (the tool name and its arguments).
5. The code validates the arguments, runs the tool on the SQLite database and returns the result to the LLM. This repeats until the LLM answers with text.
6. For a delete request, the tool only returns a pending confirmation. The interface shows Confirm and Cancel buttons, and the expense is deleted only after Confirm.
7. The final text is shown to the user, and the expense table in the sidebar is refreshed.

## What the LLM decides

- Whether the message is an add, a query, a delete or something unclear.
- Which tool to call and with which arguments (amount, category, date, date range, id).
- When to ask a clarifying question instead of calling a tool.
- How to explain a tool result or an error to the user.

## What the code decides (not the LLM)

- Validation of amounts, categories and dates.
- The actual deletion, which happens only after the user presses Confirm.
- Error messages when a tool or the API fails, so the app keeps running.