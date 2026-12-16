"""Day 9 backup web app. Use this ONLY if you can't run Claude Code.

It shows your Day 6 policy bot in a web page.
Run from the course folder:
    streamlit run day09/app_fallback.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from common import full_cost
from day06.policy_bot import answer_from_policies

st.set_page_config(page_title="Acme Policy Bot")
st.title("Acme Policy Bot")

if "chat" not in st.session_state:
    st.session_state.chat = []

if st.button("Reset chat"):
    st.session_state.chat = []

for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

question = st.chat_input("Ask about your Acme Health plan")
if question:
    st.session_state.chat.append(("user", question))
    with st.spinner("Thinking..."):
        answer, usage = answer_from_policies(question)
    st.session_state.chat.append(("assistant", f"{answer}\n\n:grey[Cost: ${full_cost(usage):.5f}]"))
    st.rerun()
