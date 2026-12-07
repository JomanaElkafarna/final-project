import streamlit as st

import db
import fake_agent as agent  # later: import agent

db.init_db()

st.set_page_config(page_title="SpendWise Agent")
st.title("SpendWise Agent")

if "history" not in st.session_state:
    st.session_state.history = []
if "pending_delete" not in st.session_state:
    st.session_state.pending_delete = None

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

msg = st.chat_input("e.g. I spent 50 on food today")
if msg:
    st.session_state.history.append(("user", msg))
    result = agent.agent_reply(msg, [])
    st.session_state.history.append(("assistant", result["text"]))
    st.session_state.pending_delete = result["pending_delete"]
    st.rerun()

if st.session_state.pending_delete is not None:
    expense_id = st.session_state.pending_delete
    expense = db.get_expense(expense_id)
    if expense is None:
        st.session_state.pending_delete = None
        st.rerun()
    st.warning(f"Delete this expense? {expense}")
    col1, col2 = st.columns(2)
    if col1.button("Confirm delete"):
        db.remove_expense(expense_id)
        st.session_state.history.append(("assistant", f"Deleted expense #{expense_id}."))
        st.session_state.pending_delete = None
        st.rerun()
    if col2.button("Cancel"):
        st.session_state.history.append(("assistant", "Cancelled. Nothing was deleted."))
        st.session_state.pending_delete = None
        st.rerun()

st.sidebar.subheader("All expenses")
st.sidebar.dataframe(db.select_expenses())