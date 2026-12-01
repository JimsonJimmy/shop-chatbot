# On Streamlit Cloud, Linux's built-in sqlite3 is too old for Chroma: swap in a newer one.
# On your Mac this package isn't installed, so nothing happens.
try:
    __import__("pysqlite3")
    import sys
    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass

import streamlit as st
import build_index  # builds chroma_db from documents/ when the app starts (the cloud has no copy)
from agent import ask_with_tools

MAX_QUESTIONS = 20  # per visitor, so a public link can't run up your bill

st.title("Kärntner Radwerkstatt")
st.info(
    "You are chatting with an AI assistant, not a person. "
    "It answers from the shop's documents and price list and can make mistakes, "
    "so please confirm anything important with Markus. "
    "Please don't type personal details such as your address or bank data."
)

if "history" not in st.session_state:
    st.session_state.history = []
    st.session_state.chat = []

for role, text in st.session_state.chat:
    with st.chat_message(role):
        st.write(text)

question = st.chat_input("Ask about prices, opening hours, repairs...")

if question and len(st.session_state.chat) >= MAX_QUESTIONS * 2:
    st.warning("You've reached the limit for this chat. Please call us on 0463 / 555 01 23.")
elif question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Looking it up..."):
        answer = ask_with_tools(question, st.session_state.history)
    answer = answer.replace("\n(Sources:", "\n\n(Sources:")
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state.chat.append(("user", question))
    st.session_state.chat.append(("assistant", answer))