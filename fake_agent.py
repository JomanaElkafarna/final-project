import re

import tools


def agent_reply(message, history=None):
    m = message.lower().strip()

    # add: "I spent 50 on food"
    add = re.search(r"spent (-?\d+(?:\.\d+)?) on (\w+)", m)
    if add:
        result = tools.add_expense(float(add.group(1)), add.group(2))
        if "error" in result:
            return {"text": f"Could not save: {result['error']}", "pending_delete": None}
        return {
            "text": f"Saved expense #{result['id']}: {add.group(1)} on {add.group(2)}.",
            "pending_delete": None,
        }

    # delete: "delete 3"
    delete = re.search(r"delete (\d+)", m)
    if delete:
        result = tools.delete_expense(int(delete.group(1)))
        if "error" in result:
            return {"text": result["error"], "pending_delete": None}
        return {
            "text": f"Please confirm deleting expense #{result['id']}.",
            "pending_delete": result["id"],
        }

    # query: "how much did I spend on food"
    if "how much" in m or "total" in m:
        category = next((c for c in tools.CATEGORIES if c in m), None)
        result = tools.query_expenses(category=category)
        if "error" in result:
            return {"text": result["error"], "pending_delete": None}
        if result["count"] == 0:
            return {"text": "No expenses found.", "pending_delete": None}
        return {
            "text": f"Total: {result['total']} across {result['count']} expenses.",
            "pending_delete": None,
        }

    return {
        "text": "I did not understand. Try: 'I spent 50 on food', "
        "'how much did I spend on food', or 'delete 3'.",
        "pending_delete": None,
    }