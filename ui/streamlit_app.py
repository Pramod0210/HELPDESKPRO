import streamlit as st
import requests
import uuid
import os

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="HelpDeskPro", layout="wide")

st.title("HelpDeskPro – AI Assistant")


# Session state

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar: Document Upload

st.sidebar.header("Upload Knowledge Document")

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF / DOCX / MD",
    type=["pdf", "docx", "md"],
)

if uploaded_file and st.sidebar.button("Upload"):
    files = {"file": uploaded_file}
    resp = requests.post(f"{API_BASE}/documents/upload", files=files)

    if resp.status_code == 200:
        st.sidebar.success("Document uploaded & queued for processing")
    else:
        st.sidebar.error("Upload failed")


# Chat Interface

st.subheader("Ask a Question")

with st.form("chat_form"):
    question = st.text_input("Enter your question")
    submitted = st.form_submit_button("Ask")

if submitted and question:
    payload = {
        "question": question,
        "thread_id": st.session_state.thread_id,
    }

    resp = requests.post(f"{API_BASE}/chat/query", json=payload)

    if resp.status_code == 200:
        data = resp.json()

        st.session_state.thread_id = data["thread_id"]

        st.session_state.messages.append(
            {
                "id": str(uuid.uuid4()),
                "question": question,   
                "answer": data["answer"],
                "sources": data.get("sources", []),
            }
        )



# Display Chat History

for msg in st.session_state.messages:
    st.markdown(f"** Question:** {msg['question']}")
    st.markdown(f"** Answer:** {msg['answer']}")

    if msg["sources"]:
        with st.expander(" Sources"):
            for s in msg["sources"]:
                st.markdown(f"- {s}")

    # Feedback buttons
    col1, col2 = st.columns(2)

    with col1:
        if st.button("👍 Helpful", key=f"helpful-{msg['id']}"):
            requests.post(
                f"{API_BASE}/feedback/submit",
                json={
                    "message_id": msg["id"],
                    "thread_id": st.session_state.thread_id,
                    "rating": "HELPFUL",
                    "query": msg["question"],
                },
            )
            st.success("Thanks for the feedback!")

    with col2:
        if st.button("👎 Not Helpful", key=f"nothelpful-{msg['id']}"):
            requests.post(
                f"{API_BASE}/feedback/submit",
                json={
                    "message_id": msg["id"],
                    "thread_id": st.session_state.thread_id,
                    "rating": "NOT_HELPFUL",
                    "comment": "Agent marked as not helpful",
                    "query": msg["question"],
                },
            )
            st.warning("Escalated to expert review")

    st.divider()
