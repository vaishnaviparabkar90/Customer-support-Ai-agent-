
import os

import streamlit as st
import requests
import uuid
import dotenv

dotenv.load_dotenv()
# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Customer AI Agent",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)
BACKEND_API_URL= os.getenv("BACKEND_API_URL")

# ==================================================
# SESSION STATE
# ==================================================

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("Customer AI Agent")

    st.caption("E-commerce Customer Support")

    st.divider()

    if st.button("＋ New Conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("You can ask about")

    st.markdown("""
    📦 Order details and tracking

    💳 Payments and transactions

    🛍️ Product information

    🔄 Returns and refunds

    📋 Store policies

    ❓ General queries
    """)


# ==================================================
# MAIN CHAT AREA
# ==================================================

st.title("Customer AI Agent")

st.caption("Your shopping support assistant. How can I help you today?")

st.divider()


# ==================================================
# WELCOME MESSAGE
# ==================================================

if not st.session_state.messages:

    with st.chat_message("assistant"):
        st.markdown("""
        **Hello! 👋 Welcome.**

        I'm your customer support assistant.

        I can help you with your orders, payments, products,
        returns and other queries.

        How can I assist you today?
        """)


# ==================================================
# DISPLAY CHAT HISTORY
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==================================================
# BACKEND COMMUNICATION
# ==================================================

def send_message(user_message):

    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    try:

        response = requests.post(
            BACKEND_API_URL,
            json={
                "message": user_message,
                "thread_id": st.session_state.thread_id
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        st.session_state.thread_id = data["thread_id"]

        assistant_response = data["response"]

    except requests.exceptions.RequestException:

        assistant_response = (
            "Sorry, I couldn't connect to the server. "
            "Please check whether the backend is running."
        )

    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_response
    })


# ==================================================
# CHAT INPUT
# ==================================================

user_input = st.chat_input("Message Customer AI Agent...")

if user_input:

    with st.spinner("Customer AI Agent is typing..."):
        send_message(user_input)

    st.rerun()
