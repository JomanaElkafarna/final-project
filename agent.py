import json
import os
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

import tools

load_dotenv()

DEFAULT_BASE_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = """You are SpendWise, a helpful personal expense assistant agent.
Your job is to understand the user's request and decide which tool(s) to call.

Guidelines:
- Use `add_expense` when the user wants to record or add a new expense.
  Valid categories are: food, transport, study, bills, entertainment, other.
  Map similar words naturally to the closest valid category when clear (e.g., "lunch", "coffee", "groceries" -> "food"; "uber", "bus", "taxi" -> "transport"; "book", "course" -> "study"; "electricity", "internet", "water" -> "bills"; "movie", "games" -> "entertainment"; otherwise "other").
  Use YYYY-MM-DD for `date` if a specific date is mentioned; otherwise omit it so today's date is used.
- Use `query_expenses` when the user asks how much they spent, asks for totals, lists, or filters expenses by category or date range (`from_date`, `to_date` in YYYY-MM-DD).
- Use `delete_expense` when the user asks to delete an expense by ID. Never delete without calling `delete_expense` first, because confirmation is handled by the interface.
- If a tool returns an error or no results, explain it clearly and helpfully without making up numbers or fake expenses.
- If the user's message is unclear or unrelated to expenses, ask a brief clarifying question or explain what you can do.
"""

TOOLS_SCHEMA: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "add_expense",
            "description": "Add a new expense record to the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Positive expense amount.",
                    },
                    "category": {
                        "type": "string",
                        "enum": tools.CATEGORIES,
                        "description": "Expense category.",
                    },
                    "date": {
                        "type": "string",
                        "description": "Optional date in YYYY-MM-DD format.",
                    },
                    "note": {
                        "type": "string",
                        "description": "Optional short note about the expense.",
                    },
                },
                "required": ["amount", "category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_expenses",
            "description": "Query expenses and compute total and count with optional filters.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": tools.CATEGORIES,
                        "description": "Optional category filter.",
                    },
                    "from_date": {
                        "type": "string",
                        "description": "Optional start date in YYYY-MM-DD format.",
                    },
                    "to_date": {
                        "type": "string",
                        "description": "Optional end date in YYYY-MM-DD format.",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_expense",
            "description": "Request deletion of an expense by ID; returns pending_confirmation for user approval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expense_id": {
                        "type": "integer",
                        "description": "ID of the expense to delete.",
                    }
                },
                "required": ["expense_id"],
            },
        },
    },
]


def _get_endpoint_and_headers() -> tuple[str, str, Dict[str, str]]:
    api_key = (os.getenv("LLM_API_KEY") or "").strip()
    model = (os.getenv("LLM_MODEL") or "").strip() or DEFAULT_MODEL
    base_url = (os.getenv("LLM_BASE_URL") or "").strip()

    if not base_url:
        endpoint = DEFAULT_BASE_URL
    elif base_url.endswith("/chat/completions"):
        endpoint = base_url
    else:
        endpoint = base_url.rstrip("/") + "/chat/completions"

    headers = {
        "Content-Type": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    return api_key, model, endpoint, headers


def _execute_tool(name: str, arguments_json: str) -> tuple[Dict[str, Any], Optional[int]]:
    pending_delete: Optional[int] = None

    try:
        args = json.loads(arguments_json) if arguments_json else {}
        if not isinstance(args, dict):
            return {"error": "Invalid tool arguments format."}, None
    except json.JSONDecodeError:
        return {"error": "Model produced invalid JSON for tool arguments."}, None

    try:
        if name == "add_expense":
            result = tools.add_expense(
                amount=args.get("amount"),
                category=args.get("category", "other"),
                date=args.get("date"),
                note=args.get("note", ""),
            )
            return result, None

        if name == "query_expenses":
            result = tools.query_expenses(
                category=args.get("category"),
                from_date=args.get("from_date"),
                to_date=args.get("to_date"),
            )
            return result, None

        if name == "delete_expense":
            result = tools.delete_expense(expense_id=args.get("expense_id"))
            if result.get("status") == "pending_confirmation":
                pending_delete = result.get("id")
            return result, pending_delete

        return {"error": f"Unknown tool: {name}"}, None
    except Exception as exc:
        return {"error": f"Tool execution failed: {exc}"}, None


def _build_messages(message: str, history: Optional[List[tuple[str, str]]] = None) -> List[Dict[str, Any]]:
    messages: List[Dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    if history:
        for role, content in history[-10:]:
            mapped_role = "assistant" if role == "assistant" else "user"
            if isinstance(content, str) and content.strip():
                messages.append({"role": mapped_role, "content": content})

    # Avoid duplicating the current user message if the caller already appended it at the end of history
    if not messages or messages[-1].get("role") != "user" or messages[-1].get("content") != message:
        messages.append({"role": "user", "content": message})

    return messages


def agent_reply(message: str, history: Optional[List[tuple[str, str]]] = None) -> Dict[str, Any]:
    if not isinstance(message, str) or not message.strip():
        return {
            "text": "Please enter a message so I can help with your expenses.",
            "pending_delete": None,
        }

    api_key, model, endpoint, headers = _get_endpoint_and_headers()
    if not api_key:
        return {
            "text": "Missing LLM_API_KEY in your .env file. Please add your API key and model name, then try again.",
            "pending_delete": None,
        }

    messages = _build_messages(message.strip(), history)
    pending_delete: Optional[int] = None

    try:
        # Allow up to 3 tool-calling rounds per user message
        for _ in range(5):
            payload = {
                "model": model,
                "messages": messages,
                "tools": TOOLS_SCHEMA,
                "tool_choice": "auto",
                "temperature": 0.2,
            }

            response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
            if response.status_code >= 400:
                return {
                    "text": f"LLM request failed (HTTP {response.status_code}). Check your LLM_API_KEY, LLM_MODEL, or connection and try again.",
                    "pending_delete": None,
                }

            data = response.json()
            choices = data.get("choices") or []
            if not choices:
                return {
                    "text": "Received an empty response from the model. Please try again.",
                    "pending_delete": None,
                }

            assistant_msg = choices[0].get("message") or {}
            tool_calls = assistant_msg.get("tool_calls") or []

            if not tool_calls:
                reply_text = (assistant_msg.get("content") or "").strip()
                if not reply_text:
                    reply_text = "I could not generate a response. Please try phrasing your request differently."
                return {
                    "text": reply_text,
                    "pending_delete": pending_delete,
                }

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_msg.get("content"),
                    "tool_calls": tool_calls,
                }
            )

            for call in tool_calls:
                call_id = call.get("call_id") or call.get("id") or ""
                fn = call.get("function") or {}
                fn_name = fn.get("name") or ""
                fn_args = fn.get("arguments") or "{}"

                tool_output, call_pending_delete = _execute_tool(fn_name, fn_args)
                if call_pending_delete is not None:
                    pending_delete = call_pending_delete

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": json.dumps(tool_output),
                    }
                )

        return {
            "text": "I completed the tool checks, but could not finalize a summary. Please try again.",
            "pending_delete": pending_delete,
        }

    except requests.Timeout:
        return {
            "text": "The request timed out while contacting the LLM service. Please try again.",
            "pending_delete": None,
        }
    except requests.RequestException as exc:
        return {
            "text": f"Network error while contacting the LLM service: {exc}",
            "pending_delete": None,
        }
    except Exception as exc:
        return {
            "text": f"Unexpected error in agent: {exc}",
            "pending_delete": None,
        }