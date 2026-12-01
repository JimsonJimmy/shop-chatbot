import streamlit as st
from agent import ask_with_tools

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

if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Looking it up..."):
        answer = ask_with_tools(question, st.session_state.history)
    answer = answer.replace("\n(Sources:", "\n\n(Sources:")
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state.chat.append(("user", question))
    st.session_state.chat.append(("assistant", answer))
