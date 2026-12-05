"""Streamlit client for the Enterprise IT Helpdesk FastAPI service."""

import ast
from datetime import datetime
from html import escape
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


def parse_json_answer(answer: object) -> object | None:
    """Return a JSON payload when an answer contains only JSON."""
    if not isinstance(answer, str):
        return answer
    try:
        return json.loads(answer)
    except (TypeError, json.JSONDecodeError):
        return None


def is_ticket(value: object) -> bool:
    """Identify the ticket objects returned by the ticket tools."""
    return isinstance(value, dict) and {"id", "subject", "description", "status"}.issubset(value)


def format_ticket_time(value: object) -> str:
    """Make ISO timestamps compact and readable."""
    if not isinstance(value, str) or not value:
        return "Not available"
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return timestamp.strftime("%d %b %Y, %I:%M %p UTC")
    except ValueError:
        return value


def render_ticket(ticket: dict) -> None:
    """Display one ticket as a readable support card."""
    ticket_id = escape(str(ticket.get("id", "-")))
    subject = str(ticket.get("subject", "Untitled ticket"))
    status = str(ticket.get("status", "unknown"))
    status_label = escape(status.replace("_", " ").title())

    with st.container(border=True):
        title, status_column = st.columns([4, 1])
        with title:
            st.subheader(f"Ticket #{ticket_id} - {subject}")
        with status_column:
            st.markdown(
                f'<div class="ticket-status status-{escape(status.lower())}">{status_label}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("**Description**")
        st.write(str(ticket.get("description", "No description provided.")))

        created, updated, requester = st.columns(3)
        created.caption(f"Created\n{format_ticket_time(ticket.get('created_at'))}")
        updated.caption(f"Last updated\n{format_ticket_time(ticket.get('updated_at'))}")
        requester.caption(f"Requester\n{ticket.get('user_id', 'Not available')}")


def render_ticket_result(payload: object) -> bool:
    """Render known ticket-tool responses and report whether one was handled."""
    # The backend wraps every tool result in a list. A list-tickets result is
    # therefore a list containing the ticket list.
    if (
        isinstance(payload, list)
        and len(payload) == 1
        and isinstance(payload[0], list)
        and (not payload[0] or all(is_ticket(ticket) for ticket in payload[0]))
    ):
        payload = payload[0]

    if is_ticket(payload):
        st.markdown("#### Ticket created / updated")
        render_ticket(payload)
        return True

    if isinstance(payload, list) and (not payload or all(is_ticket(ticket) for ticket in payload)):
        st.markdown("#### Support tickets")
        if not payload:
            st.info("No tickets found.")
            return True
        st.caption(f"{len(payload)} ticket{'s' if len(payload) != 1 else ''} found")
        for ticket in payload:
            render_ticket(ticket)
        return True

    return False


def display_answer(answer: object) -> None:
    """Render ticket results as cards, while preserving regular assistant text."""
    answer = clean_model_answer(answer)
    payload = parse_json_answer(answer)
    if render_ticket_result(payload):
        return
    if payload is not None:
        st.json(payload)
    else:
        st.markdown(str(answer))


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
      [data-testid="stVerticalBlockBorderWrapper"] {
        background: #101010; border-color: #323232; border-radius: 14px;
      }
      .ticket-status { margin-top: .35rem; text-align: center; padding: .35rem .45rem;
        border-radius: 999px; font-size: .75rem; font-weight: 750; text-transform: uppercase;
        letter-spacing: .04em; background: #e6e6e6; color: #080808; }
      .status-new { background: #cfe8ff; color: #072846; }
      .status-in_progress { background: #ffe6a3; color: #513900; }
      .status-pending_user { background: #e7d9ff; color: #35146a; }
      .status-resolved, .status-closed { background: #c9f5d6; color: #06391a; }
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
