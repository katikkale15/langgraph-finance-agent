# web/app.py
import sys
from pathlib import Path

# Ensure project root is on path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st
from app.graph import run_query
from app_config.settings import settings

# ─── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title="Finance Assistant",
    page_icon="📈",
    layout="wide",
)

# ─── Session State Defaults ──────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "user_id" not in st.session_state:
    st.session_state.user_id = "default-user"

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")

    st.markdown("**Portfolio Tickers**")
    st.code(", ".join(settings.TICKERS))

    st.markdown("**User ID**")
    user_id_input = st.text_input(
        "User ID", value=st.session_state.user_id, label_visibility="collapsed"
    )
    st.session_state.user_id = user_id_input

    mergers_focus = st.toggle("🔍 M&A Scanner Mode", value=False)

    st.divider()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.last_result = None
        st.rerun()

    st.divider()
    st.caption("Powered by Ollama + LangGraph + Mem0")

# ─── Main Header ─────────────────────────────────────────────
st.title("📈 Finance Assistant")
st.caption("Ask anything about your portfolio, stocks, news, or upcoming M&A deals.")

# ─── Portfolio + Risk Snapshot ────────────────────────────────
if st.session_state.last_result:
    result = st.session_state.last_result
    col1, col2 = st.columns(2)

    with col1:
        with st.expander("📊 Portfolio Summary", expanded=False):
            st.text(result.get("portfolio_summary", "No data"))

    with col2:
        with st.expander("⚠️ Risk Assessment", expanded=False):
            st.text(result.get("risk_summary", "No data"))

# ─── Chat History ────────────────────────────────────────────
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ─── Chat Input ──────────────────────────────────────────────
if prompt := st.chat_input("Ask about your portfolio, stocks, or M&A news..."):

    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run graph
    with st.chat_message("assistant"):
        with st.spinner("Analysing your portfolio and market data..."):
            try:
                result = run_query(
                    user_query=prompt,
                    user_id=st.session_state.user_id,
                    session_id="streamlit-session",
                    mergers_focus=mergers_focus,
                )

                answer = result.get("final_answer", "Sorry, I could not generate an answer.")
                st.session_state.last_result = result

            except Exception as e:
                answer = f"Error: {str(e)}"

        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
