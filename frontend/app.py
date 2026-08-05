# import json
# import requests
# import streamlit as st

# st.set_page_config(page_title="Intelligent Loan Advisor", layout="wide")

# try:
#     BACKEND_URL = st.secrets.get("backend_url", "http://localhost:8000")
# except FileNotFoundError:
#     BACKEND_URL = "http://localhost:8000"

# QUERY_ENDPOINT = f"{BACKEND_URL}/query"

# if "messages" not in st.session_state:
#     st.session_state["messages"] = []

# if "tool_calls" not in st.session_state:
#     st.session_state["tool_calls"] = []

# st.title("Intelligent Loan Advisor Chat")
# st.write("Ask loan eligibility, policy, documents, or repayment questions.")

# with st.sidebar:
#     st.header("Settings")
#     backend_url = st.text_input("Backend URL", BACKEND_URL)
#     use_backend = st.button("Update backend URL")
#     if use_backend:
#         st.session_state["backend_url"] = backend_url
#         st.success("Backend URL updated")

# if st.session_state.get("backend_url"):
#     QUERY_ENDPOINT = f"{st.session_state['backend_url'].rstrip('/')}/query"

# with st.form(key="query_form", clear_on_submit=True):
#     user_query = st.text_area("Your question", height=120)
#     loan_type = st.selectbox(
#         "Loan type (optional)",
#         ["", "personal", "home", "business", "auto", "education"],
#     )
#     submitted = st.form_submit_button("Send")

# if submitted and user_query:
#     payload = {"query": user_query}
#     if loan_type:
#         payload["loan_type"] = loan_type
#     try:
#         response = requests.post(QUERY_ENDPOINT, json=payload, timeout=30)
#         response.raise_for_status()
#         result = response.json()
#     except Exception as exc:
#         st.error(f"Error contacting backend: {exc}")
#         result = None

#     if result:
#         st.session_state["messages"].append({"role": "user", "text": user_query})
#         st.session_state["messages"].append({"role": "assistant", "text": result.get("response", "No answer returned."), "tool": result.get("tool_name"), "tool_result": result.get("tool_result")})

# for message in st.session_state["messages"]:
#     if message["role"] == "user":
#         st.markdown(f"**You:** {message['text']}")
#     else:
#         st.markdown(f"**Advisor:** {message['text']}")
#         if message.get("tool"):
#             with st.expander(f"Tool called: {message['tool']}"):
#                 tool_result = message.get("tool_result")
#                 if tool_result:
#                     st.write("**Tool status:**", tool_result.get("status"))
#                     st.write("**Tool confidence:**", tool_result.get("confidence"))
#                     st.write("**Tool data:**")
#                     st.json(tool_result.get("data", {}))
#                     if tool_result.get("citations"):
#                         st.write("**Tool citations:**")
#                         st.json(tool_result.get("citations"))
#                 else:
#                     st.write("Tool metadata was available, but no detailed result was returned.")

# with st.expander("Conversation history"):
#     for message in st.session_state["messages"]:
#         role = "You" if message["role"] == "user" else "Advisor"
#         st.markdown(f"- **{role}:** {message['text']}")

"""
Streamlit frontend for the Intelligent Loan Advisor.
Talks to the FastAPI backend (backend/agent.py) over HTTP.
"""

import os
from datetime import datetime

import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
API_BASE_URL = os.environ.get("LOAN_ADVISOR_API_URL", "http://localhost:8000")
REQUEST_TIMEOUT = 30  # seconds, used for lightweight GET calls (health/products/stats)
QUERY_TIMEOUT = 90  # seconds, LLM synthesis on /query can take 20-30s+

st.set_page_config(
    page_title="Intelligent Loan Advisor",
    page_icon="🏦",
    layout="wide",
)


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------
def api_get(path: str, params: dict | None = None):
    try:
        resp = requests.get(f"{API_BASE_URL}{path}", params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def api_post(path: str, payload: dict, timeout: int = REQUEST_TIMEOUT):
    try:
        resp = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_health():
    return api_get("/health")


def get_products():
    return api_get("/products")


def get_stats():
    return api_get("/stats")


def submit_query(query: str, user_role: str | None, loan_type: str | None):
    payload = {"query": query}
    if user_role and user_role != "None":
        payload["user_role"] = user_role
    if loan_type and loan_type != "None":
        payload["loan_type"] = loan_type
    return api_post("/query", payload, timeout=QUERY_TIMEOUT)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {role, content, meta}


# ---------------------------------------------------------------------------
# Sidebar: system status, products, stats
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🏦 Loan Advisor")
    st.caption(f"API: {API_BASE_URL}")

    health, health_err = get_health()
    if health_err:
        st.error("Backend unreachable")
        st.caption(health_err)
    else:
        status_ok = health.get("agent_initialized")
        if status_ok:
            st.success("Backend online")
        else:
            st.warning("Agent not initialized yet")

    st.divider()

    st.subheader("Query Options")
    user_role = st.selectbox(
        "Your role",
        ["None", "manager", "operations", "relationship_manager"],
        help="Optional context passed to the agent",
    )
    loan_type = st.selectbox(
        "Loan type of interest",
        ["None", "Home Loan", "Personal Loan", "Education Loan"],
    )

    st.divider()

    st.subheader("Available Products")
    products, products_err = get_products()
    if products_err:
        st.caption("Unable to load products")
    elif products:
        for p in products.get("products", []):
            st.write(f"• {p}")

    st.divider()

    with st.expander("System Statistics"):
        stats, stats_err = get_stats()
        if stats_err:
            st.caption("Unable to load stats")
        elif stats:
            for key, value in stats.items():
                st.write(f"**{key}**: {value}")

    st.divider()
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()


# ---------------------------------------------------------------------------
# Main: chat interface
# ---------------------------------------------------------------------------
st.header("Ask about loan products, eligibility, documents, and rates")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        meta = msg.get("meta")
        if meta:
            confidence = meta.get("confidence", 0.0)
            badge = "🟢" if confidence >= 0.7 else "🟡" if confidence >= 0.4 else "🔴"
            st.caption(f"{badge} Confidence: {confidence:.2f} | {meta.get('processing_time_ms', 0):.0f} ms")

            if meta.get("requires_escalation"):
                st.warning("⚠️ This response requires human review / escalation.")

            citations = meta.get("citations") or []
            if citations:
                with st.expander(f"Sources ({len(citations)})"):
                    for c in citations:
                        st.write(f"- **{c.get('source_file', 'Unknown')}** (Page {c.get('page_number', '?')})")
                        excerpt = c.get("excerpt")
                        if excerpt:
                            st.caption(excerpt)

query = st.chat_input("Ask a question, e.g. 'What documents are needed for a home loan?'")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Searching policy documents..."):
            result, err = submit_query(query, user_role, loan_type)

        if err:
            st.error(f"Error contacting backend: {err}")
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Sorry, I couldn't reach the backend: {err}",
                "meta": None,
            })
        else:
            st.markdown(result["response"])
            confidence = result.get("confidence", 0.0)
            badge = "🟢" if confidence >= 0.7 else "🟡" if confidence >= 0.4 else "🔴"
            st.caption(f"{badge} Confidence: {confidence:.2f} | {result.get('processing_time_ms', 0):.0f} ms")

            if result.get("requires_escalation"):
                st.warning("⚠️ This response requires human review / escalation.")

            citations = result.get("citations") or []
            if citations:
                with st.expander(f"Sources ({len(citations)})"):
                    for c in citations:
                        st.write(f"- **{c.get('source_file', 'Unknown')}** (Page {c.get('page_number', '?')})")
                        excerpt = c.get("excerpt")
                        if excerpt:
                            st.caption(excerpt)

            st.session_state.messages.append({
                "role": "assistant",
                "content": result["response"],
                "meta": result,
            })

