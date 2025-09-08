import streamlit as st
from router import router
from pathlib import Path
from faq import add_faq_data, faq_chain
from sql import sql_chain


# To add first fqa in VDB
faq_csv_path = Path(__file__).parent / "resources/faq_data.csv"
add_faq_data(faq_csv_path)


# Select route based on query & get answer
def ask(query):
    route = router(query).name
    print(route, type(route))
    if route == 'faq':
        return faq_chain(query)
    elif route == 'sql':
        return sql_chain(query)
    else:
        print(f"Route {route} is not exist yet.")


# Title
st.title("E-Commerce Ai Chatbot")

query = st.chat_input("Write your question")

# Create session to keep past chats.
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Getting the user all last inputs
for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

if query:
    # User input
    with st.chat_message("user"):
        st.markdown(query)
    st.session_state.messages.append({"role": "user", "content": query})

    res = ask(query)
    # Assistant answer
    with st.chat_message("assistant"):
        st.markdown(res)
    st.session_state.messages.append({"role": "assistant", "content": res})

