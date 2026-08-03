import json
import requests
import streamlit as st

st.set_page_config(page_title="Intelligent Loan Advisor", layout="wide")

try:
    BACKEND_URL = st.secrets.get("backend_url", "http://localhost:8000")
except FileNotFoundError:
    BACKEND_URL = "http://localhost:8000"

QUERY_ENDPOINT = f"{BACKEND_URL}/query"

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "tool_calls" not in st.session_state:
    st.session_state["tool_calls"] = []

st.title("Intelligent Loan Advisor Chat")
st.write("Ask loan eligibility, policy, documents, or repayment questions.")

with st.sidebar:
    st.header("Settings")
    backend_url = st.text_input("Backend URL", BACKEND_URL)
    use_backend = st.button("Update backend URL")
    if use_backend:
        st.session_state["backend_url"] = backend_url
        st.success("Backend URL updated")

if st.session_state.get("backend_url"):
    QUERY_ENDPOINT = f"{st.session_state['backend_url'].rstrip('/')}/query"

with st.form(key="query_form", clear_on_submit=True):
    user_query = st.text_area("Your question", height=120)
    loan_type = st.selectbox(
        "Loan type (optional)",
        ["", "personal", "home", "business", "auto", "education"],
    )
    submitted = st.form_submit_button("Send")

if submitted and user_query:
    payload = {"query": user_query}
    if loan_type:
        payload["loan_type"] = loan_type
    try:
        response = requests.post(QUERY_ENDPOINT, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
    except Exception as exc:
        st.error(f"Error contacting backend: {exc}")
        result = None

    if result:
        st.session_state["messages"].append({"role": "user", "text": user_query})
        st.session_state["messages"].append({"role": "assistant", "text": result.get("response", "No answer returned."), "tool": result.get("tool_name"), "tool_result": result.get("tool_result")})

for message in st.session_state["messages"]:
    if message["role"] == "user":
        st.markdown(f"**You:** {message['text']}")
    else:
        st.markdown(f"**Advisor:** {message['text']}")
        if message.get("tool"):
            with st.expander(f"Tool called: {message['tool']}"):
                tool_result = message.get("tool_result")
                if tool_result:
                    st.write("**Tool status:**", tool_result.get("status"))
                    st.write("**Tool confidence:**", tool_result.get("confidence"))
                    st.write("**Tool data:**")
                    st.json(tool_result.get("data", {}))
                    if tool_result.get("citations"):
                        st.write("**Tool citations:**")
                        st.json(tool_result.get("citations"))
                else:
                    st.write("Tool metadata was available, but no detailed result was returned.")

with st.expander("Conversation history"):
    for message in st.session_state["messages"]:
        role = "You" if message["role"] == "user" else "Advisor"
        st.markdown(f"- **{role}:** {message['text']}")
