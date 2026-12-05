"""Streamlit client for the Enterprise IT Helpdesk FastAPI service."""

import ast
import json

import requests
import streamlit as st


DEFAULT_API_URL = "http://127.0.0.1:8000"


def api_url(base_url: str, path: str) -> str:
    return f"{base_url.rstrip('/')}{path}"


def clean_model_answer(answer: object) -> object:
    """Extract text from serialized LangChain content blocks returned by the API."""
    if not isinstance(answer, str):
        return answer

    try:
        parsed = json.loads(answer)
    except json.JSONDecodeError:
        try:
            # Some model providers serialize content blocks as Python literals.
            parsed = ast.literal_eval(answer)
        except (SyntaxError, ValueError):
            return answer

    if isinstance(parsed, dict) and parsed.get("type") == "text":
        return str(parsed.get("text", ""))
    if isinstance(parsed, list):
        text_parts = [
            str(block["text"])
            for block in parsed
            if isinstance(block, dict) and block.get("type") == "text" and "text" in block
        ]
        if text_parts:
            return "\n\n".join(text_parts)
    return answer


def display_answer(answer: object) -> None:
    """Render tool JSON nicely, while preserving regular assistant text."""
    answer = clean_model_answer(answer)
    if not isinstance(answer, str):
        st.json(answer)
        return
    try:
        st.json(json.loads(answer))
    except (TypeError, json.JSONDecodeError):
        st.markdown(answer)


st.set_page_config(
    page_title="Helpdesk AI",
    page_icon="🛟",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .stApp { background: #050505; color: #ffffff; }
      [data-testid="stAppViewContainer"] { background: #050505; }
      [data-testid="stHeader"] { background: #050505; }
      [data-testid="stSidebar"] { background: #0d0d0d; border-right: 1px solid #2a2a2a; }
      [data-testid="stSidebar"] * { color: #ffffff; }
      h1, h2, h3, p, label, .stCaption { color: #ffffff !important; }
      .hero { padding: 1.1rem 0 1.5rem; }
      .hero h1 { margin: 0; color: #ffffff; font-size: 2.1rem; }
      .hero p { color: #b8b8b8; margin: .35rem 0 0; }
      .status-pill { display: inline-block; padding: .28rem .7rem; border-radius: 99px;
        background: #ffffff; color: #050505; font-weight: 700; font-size: .82rem; }
      div[data-testid="stChatMessage"] { border-radius: 14px; background: #111111; border: 1px solid #292929; }
      div[data-testid="stChatMessage"] p { color: #ffffff !important; }
      .stTextInput input, .stSelectbox [data-baseweb="select"] > div {
        background: #151515 !important; color: #ffffff !important; border-color: #424242 !important;
      }
      .stTextInput input::placeholder { color: #909090; }
      .stButton > button { background: #ffffff; color: #050505; border: 1px solid #ffffff; font-weight: 650; }
      .stButton > button:hover { background: #cfcfcf; color: #050505; border-color: #cfcfcf; }
      [data-testid="stChatInput"] { background: #151515; border: 1px solid #424242; }
      [data-testid="stChatInput"] textarea { color: #ffffff !important; }
      [data-testid="stCodeBlock"] { border: 1px solid #303030; }
      hr { border-color: #303030; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Workspace")
    base_url = st.text_input("Backend URL", value=DEFAULT_API_URL)
    role = st.selectbox("Mode", options=["user", "admin"], format_func=str.title)
    user_id = st.text_input("User ID", value="employee-001", help="Passed directly to the backend; no authentication is used.")
    st.divider()
    st.caption("Connected routes")
    st.code("GET  /ping\nPOST /ask_question\nPOST /index_documents", language="text")

    if st.button("Check backend", use_container_width=True):
        try:
            response = requests.get(api_url(base_url, "/ping"), timeout=5)
            response.raise_for_status()
            st.success(response.json().get("message", "Backend is online"))
        except requests.RequestException as error:
            st.error(f"Could not reach the backend: {error}")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.markdown(
    f"""<div class="hero"><span class="status-pill">{role.title()} mode</span>
    <h1>How can we help?</h1>
    <p>Ask about VPN, email, access, devices, or an existing support ticket.</p></div>""",
    unsafe_allow_html=True,
)

if role == "admin":
    with st.expander("Knowledge base administration", expanded=False):
        st.write("Index the approved helpdesk knowledge base configured by the backend.")
        if st.button("Index documents", type="primary"):
            try:
                with st.spinner("Indexing approved documents…"):
                    response = requests.post(api_url(base_url, "/index_documents"), timeout=120)
                    response.raise_for_status()
                st.success(response.json().get("message", "Documents indexed successfully."))
                st.json(response.json())
            except requests.RequestException as error:
                detail = error.response.text if getattr(error, "response", None) else str(error)
                st.error(f"Indexing failed: {detail}")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        display_answer(message["content"])

prompt = st.chat_input("Describe your issue…")
if prompt:
    if not user_id.strip():
        st.warning("Enter a User ID in the sidebar before sending a request.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Checking the helpdesk knowledge base…"):
                response = requests.post(
                    api_url(base_url, "/ask_question"),
                    data={"query": prompt, "user_id": user_id.strip(), "role": role},
                    timeout=90,
                )
                response.raise_for_status()
            answer = clean_model_answer(response.json().get("data", "The backend returned no answer."))
            display_answer(answer)
        except requests.RequestException as error:
            detail = error.response.text if getattr(error, "response", None) else str(error)
            answer = f"Request failed: {detail}"
            st.error(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
