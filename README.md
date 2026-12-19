# SpendWise Agent

SpendWise Agent is a chat-based expense tracker. The user writes in plain English or Arabic (for example "I spent 20 on transport yesterday"), and an LLM agent decides which tool to call: add an expense, query expenses, or delete an expense. Data is stored locally in SQLite.

**Team:** Shahd Batrawi and Jumana Elkafarna (AI Agents Final Project, MIT Program for Gazan Students at AUC, Fall 2026).

**Agent features used:**
- **Tool use:** the LLM chooses between `add_expense`, `query_expenses`, and `delete_expense` (`agent.py`, `tools.py`).
- **Retrieval:** `query_expenses` retrieves data from SQLite with category and date filters (`db.py`).
- **Human approval:** deletion only happens after the user clicks Confirm (`app.py`).
- **Multi-step loop:** the agent can call up to 5 tools per message before answering (`agent.py`).

## Project Structure

| Path | Purpose |
|------|---------|
| `app.py` | Streamlit chat interface and delete confirmation |
| `agent.py` | LLM agent loop, system prompt, tool schemas, API error handling |
| `tools.py` | The three tools, with input validation |
| `db.py` | SQLite database functions |
| `seed.py` | Optional: inserts sample expenses (`python seed.py`) |
| `tests/` | pytest tests for the database, tools, and agent |
| `docs/` | Architecture, test cases with evidence, limitations, contributions |

## Setup

Requires Python 3.10 or newer.

1. Clone the repository and open the project folder:
   ```bash
   git clone https://github.com/JomanaElkafarna/final-project.git
   cd final-project
   ```

2. Create and activate a virtual environment:
   - Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and add your own API key (never commit `.env`):
   ```env
   LLM_API_KEY=your_api_key_here
   LLM_MODEL=llama-3.1-8b-instant
   LLM_BASE_URL=https://api.groq.com/openai/v1
   ```

5. Run the app:
   ```bash
   streamlit run app.py
   ```

6. Run the tests:
   ```bash
   pytest -v
   ```

## Architecture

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


One request flows like this: the user sends a message in the Streamlit UI (`app.py`), `agent.py` sends it to the LLM, the LLM chooses a tool, `tools.py` validates the arguments and calls `db.py`, and the result goes back to the LLM, which writes the final reply.

The LLM decides *what to do*. The code decides *what is allowed*: it validates every argument, and it never deletes anything until the user confirms. More detail: [docs/architecture.md](docs/architecture.md).

## Design Decisions

- **Tool calling via Chat Completions:** `agent.py` talks to an OpenAI-compatible `/chat/completions` endpoint with tool schemas (`add_expense`, `query_expenses`, `delete_expense`), so the model or provider can change through environment variables without changing agent code.
- **Bounded 5-step agent loop:** the loop runs up to 5 tool-calling iterations per user message, so tool calls complete cleanly without infinite loops.
- **Human-in-the-loop deletion:** `delete_expense` returns a pending confirmation instead of deleting; `app.py` deletes only after explicit confirmation.
- **Grounded answers and error handling:** responses rely on tool and database results rather than guessing, and API errors, invalid arguments, unknown categories, or empty results return clear messages without crashing the app.

## Testing

17 automated pytest tests (12 for the database and tools, 5 for the agent; the database tests use a temporary database) and 9 application test cases run against the real LLM, including 5 failure or edge cases.

| # | Type | Case | Result |
|---|------|------|--------|
| 1 | Normal | Add an expense in English | Pass |
| 2 | Normal | Query the total | Pass |
| 3 | Normal | Add an expense in Arabic with "yesterday" | Pass |
| 4 | Normal | Delete and confirm | Pass |
| 5 | Edge | Delete and cancel (nothing is deleted) | Pass |
| 6 | Failure | Query a period with no data (no invented numbers) | Pass |
| 7 | Failure | Missing amount (asks, saves nothing) | Pass |
| 8 | Failure | Wrong API key (clear error, app keeps running) | Pass |
| 9 | Failure | Delete a non-existent ID | Pass |

Full table with inputs, expected and actual results, and screenshots: [docs/test_cases.md](docs/test_cases.md).

## Limitations

One user, one currency, six fixed categories, no editing of expenses, amounts stored as floats, dates depend on the LLM's interpretation, and results depend on the model. Details: [docs/limitations.md](docs/limitations.md).

## Contributions

| Member | Responsibilities |
|--------|------------------|
| Shahd Batrawi | Data layer (`db.py`), tools (`tools.py`), UI (`app.py`), `seed.py`, database and tools tests, architecture diagram, test cases and evidence, limitations |
| Jumana Elkafarna | Agent (`agent.py`), system prompt, LLM connection and error handling, agent tests (`tests/test_agent.py`), README setup and design decisions |

Both members worked on integration, the README, and the video. More details: [docs/contributions.md](docs/contributions.md).

## AI Assistance

We used AI tools during this project:

- **Claude (Anthropic)** helped with brainstorming, planning the work split, explaining concepts, and drafting and reviewing code, documentation, and test cases.
- The agent itself calls an LLM (`llama-3.1-8b-instant` through the Groq API) configured in `.env`.

We read, ran, and tested the code ourselves, and we are responsible for the final project. The API key is never stored in the repository.