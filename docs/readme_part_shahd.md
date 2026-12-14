## Overview

SpendWise Agent is a chat-based expense tracker. The user writes in plain English or Arabic (for example "I spent 20 on transport yesterday"), and an LLM agent decides which tool to call: add an expense, query expenses, or delete an expense. Data is stored locally in SQLite.

**Agent features used:** tool use, retrieval (SQL queries), and human approval (deletion needs a Confirm click).

## Architecture

The full diagram and the request flow are in [docs/architecture.md](docs/architecture.md).

In short: the user sends a message in the Streamlit UI (`app.py`), `agent.py` sends it to the LLM, the LLM chooses a tool, `tools.py` validates the arguments and calls `db.py`, and the result goes back to the LLM, which writes the final reply.

The LLM decides *what to do*. The code decides *what is allowed*: it validates every argument, and it never deletes anything until the user confirms.

## Testing

We have 12 automated pytest tests (database and tools, using a temporary database) and 9 application test cases run against the real LLM, including 5 failure or edge cases.

| # | Case | Result |
|---|------|--------|
| 1 | Add an expense in English | Pass |
| 2 | Query the total | Pass |
| 3 | Add an expense in Arabic with "yesterday" | Pass |
| 4 | Delete and confirm | Pass |
| 5 | Delete and cancel | Pass |
| 6 | Query a period with no data (no invented numbers) | Pass |
| 7 | Missing amount (asks, saves nothing) | Pass |
| 8 | Wrong API key (clear error, app keeps running) | Pass |
| 9 | Delete a non-existent ID | Pass |

Full table with inputs, expected and actual results, and screenshots: [docs/test_cases.md](docs/test_cases.md).

## Limitations

One user, one currency, six fixed categories, no editing of expenses, amounts stored as floats, dates depend on the LLM's interpretation, and results depend on the model. Details: [docs/limitations.md](docs/limitations.md).

## Contributions

See [docs/contributions.md](docs/contributions.md).

## AI Assistance

We used AI tools during this project:

- **Claude (Anthropic)** helped with brainstorming the idea, planning the work split, explaining concepts, and drafting and reviewing code, documentation, and test cases for the data layer, tools, UI, and tests.
- The agent itself calls an LLM through an OpenAI-compatible API (configured in `.env`).

We read, ran, and tested the code ourselves (12 pytest tests and 9 application test cases), and we are responsible for the final project. The API key is never stored in the repository.