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

