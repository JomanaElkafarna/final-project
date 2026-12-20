from unittest.mock import MagicMock, patch
import agent


def _mock_response(status_code: int, payload: dict):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = payload
    return resp


def test_add_expense_tool_call(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "llama-3.1-8b-instant")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")

    first_resp = _mock_response(
        200,
        {
            "choices": [
                {
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call_1",
                                "type": "function",
                                "function": {
                                    "name": "add_expense",
                                    "arguments": '{"amount": 50, "category": "food", "note": "lunch"}',
                                },
                            }
                        ],
                    }
                }
            ]
        },
    )
    second_resp = _mock_response(
        200,
        {"choices": [{"message": {"content": "Added $50 under food."}}]},
    )

    with (
        patch("agent.requests.post", side_effect=[first_resp, second_resp]),
        patch("agent.tools.add_expense", return_value={"id": 1, "status": "ok"}) as mock_add,
    ):
        res = agent.agent_reply("I spent 50 on food", [])

    mock_add.assert_called_once_with(amount=50, category="food", date=None, note="lunch")
    assert res["pending_delete"] is None
    assert "50" in res["text"]


def test_delete_expense_returns_pending_confirmation(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "llama-3.1-8b-instant")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")

    first_resp = _mock_response(
        200,
        {
            "choices": [
                {
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call_del",
                                "type": "function",
                                "function": {
                                    "name": "delete_expense",
                                    "arguments": '{"expense_id": 2}',
                                },
                            }
                        ],
                    }
                }
            ]
        },
    )
    second_resp = _mock_response(
        200,
        {"choices": [{"message": {"content": "Please confirm deleting expense #2."}}]},
    )

    with (
        patch("agent.requests.post", side_effect=[first_resp, second_resp]),
        patch(
            "agent.tools.delete_expense",
            return_value={"status": "pending_confirmation", "id": 2},
        ),
    ):
        res = agent.agent_reply("Delete expense 2", [])

    assert res["pending_delete"] == 2
    assert "confirm" in res["text"].lower()


def test_failure_missing_api_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.setattr(agent, "load_dotenv", lambda *args, **kwargs: None)

    res = agent.agent_reply("I spent 20 on transport", [])
    assert res["pending_delete"] is None
    assert "LLM_API_KEY" in res["text"]


def test_failure_malformed_tool_arguments(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "llama-3.1-8b-instant")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")

    first_resp = _mock_response(
        200,
        {
            "choices": [
                {
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call_bad_json",
                                "type": "function",
                                "function": {
                                    "name": "add_expense",
                                    "arguments": "{invalid json",
                                },
                            }
                        ],
                    }
                }
            ]
        },
    )
    second_resp = _mock_response(
        200,
        {"choices": [{"message": {"content": "Could not parse the expense details."}}]},
    )

    with patch("agent.requests.post", side_effect=[first_resp, second_resp]):
        res = agent.agent_reply("Add something broken", [])

    assert res["pending_delete"] is None
    assert "could not parse" in res["text"].lower()


def test_failure_http_error(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "llama-3.1-8b-instant")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")

    bad_resp = _mock_response(500, {"error": "server error"})

    with patch("agent.requests.post", return_value=bad_resp):
        res = agent.agent_reply("Show my expenses", [])

    assert res["pending_delete"] is None
    assert "500" in res["text"]