"""Day 10: the web app for your capstone bot. Ready-made: you don't need to edit this file.

It calls your handle() function from day10/helpdesk.py.
Run from the course folder:
    streamlit run day10/app.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from day07.helpdesk_tools import create_ticket
from day10.helpdesk import handle

st.set_page_config(page_title="Acme Helpdesk Bot")
st.title("Acme Helpdesk Bot")
st.caption("Ask about your plan, a claim, your ID card or billing.")

if "chat" not in st.session_state:
    st.session_state.chat = []        # list of (role, text)
    st.session_state.pending = None   # a ticket waiting for the member to confirm

for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

# A ticket Claude drafted: the member must click Confirm before it is created.
if st.session_state.pending:
    t = st.session_state.pending
    st.info(f"**Ticket to create**\n\nMember: {t.get('member_id')}\n\n"
            f"Category: {t.get('category')}\n\nSummary: {t.get('summary')}")
    confirm, cancel = st.columns(2)
    if confirm.button("Confirm"):
        ticket = create_ticket(**t)
        st.session_state.chat.append(("assistant", f"Ticket {ticket['ticket_id']} created."))
        st.session_state.pending = None
        st.rerun()
    if cancel.button("Cancel"):
        st.session_state.chat.append(("assistant", "OK, no ticket was created."))
        st.session_state.pending = None
        st.rerun()

message = st.chat_input("Type your question")
if message:
    st.session_state.chat.append(("user", message))

    def hold_for_confirm(ticket):
        st.session_state.pending = dict(ticket)
        return False                 # don't create it yet; wait for the Confirm button

    with st.spinner("Thinking..."):
        answer = handle(message, approve=hold_for_confirm)
    if st.session_state.pending:
        answer = "I've drafted a ticket for you. Please check it below and click Confirm."
    st.session_state.chat.append(("assistant", answer))
    st.rerun()
