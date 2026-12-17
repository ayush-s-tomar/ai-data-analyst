import os

import streamlit as st
from groq import Groq

from landing import render_landing
from telemetry import configure_logging
from ui_helpers import APP_CSS
from version import __version__
from workspace import render_workspace

configure_logging()
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get help": "https://github.com/ayush-s-tomar/ai-data-analyst",
        "Report a bug": "https://github.com/ayush-s-tomar/ai-data-analyst/issues",
        "About": "AI Data Analyst: ask questions about your data in plain English. Generated code runs in a restricted sandbox.",
    },
)

STATE_DEFAULTS = {"df": None, "filename": None, "filetype": None, "messages": list, "questions_asked": 0}


def init_state():
    for key, default in STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default() if callable(default) else default


def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:  # noqa: BLE001 - no secrets file configured
        key = None
    return key or os.environ.get("GROQ_API_KEY")


def render_settings():
    with st.sidebar:
        st.subheader("Settings")
        return st.text_input(
            "Your own Groq API key (optional)", type="password",
            help="Leave empty to use the shared demo key, which is limited per session.").strip()


def render_footer():
    with st.sidebar:
        st.divider()
        st.caption(f"AI Data Analyst v{__version__}")


st.markdown(f"<style>{APP_CSS}</style>", unsafe_allow_html=True)
init_state()
USER_KEY = render_settings()
GROQ_API_KEY = USER_KEY or get_api_key()
if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is not set. Add it in Streamlit Cloud (App settings, then Secrets), "
             "or in .streamlit/secrets.toml when running locally.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

if st.session_state.df is None:
    render_landing(client)
else:
    render_workspace(client, using_own_key=bool(USER_KEY))
render_footer()
