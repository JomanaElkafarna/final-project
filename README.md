## Setup

1. Clone the repository and open the project folder:
   ```bash
   git clone <repository-url>
   cd final-project
   ```

2. **Create and activate a virtual environment:**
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

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file (based on `.env.example`) and add your credentials:**
   ```env
   LLM_API_KEY=your_api_key_here
   LLM_MODEL=llama-3.1-8b-instant
   LLM_BASE_URL=[https://api.groq.com/openai/v1](https://api.groq.com/openai/v1)
     ``` 

5. Run the app and tests:
```bash
streamlit run app.py
pytest -v
```

## Design Decisions

- **Tool Calling via Chat Completions:** `agent.py` communicates with an OpenAI-compatible `/chat/completions` endpoint using tool schemas (`add_expense`, `query_expenses`, `delete_expense`), allowing model or provider updates through environment variables without changing core agent code.
- **Bounded 5-Step Agent Loop:** The loop runs up to 5 tool-calling iterations per user message so tool calls can complete cleanly without infinite loops.
- **Human-in-the-Loop Deletion:** `delete_expense` returns a pending confirmation instead of deleting immediately; `app.py` performs deletion only after explicit confirmation.
- **Grounded Answers & Error Handling:** Responses rely on tool and database results rather than guessing, and API errors, invalid arguments, unknown categories, or empty results return clear messages without crashing the app.
