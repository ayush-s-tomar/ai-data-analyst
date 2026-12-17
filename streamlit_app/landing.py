"""Landing screen: what the app does, how to start, and the upload flow."""
import os

import streamlit as st

from analyst import analyze_dataframe
from errors import describe_error
from file_readers import MAX_FILE_MB, SUPPORTED_EXTENSIONS, list_sources, read_file_to_df, sensitive_columns
from sample_data import sample_sales
from ui_helpers import FORMAT_CHIPS, STEPS, TRUST_POINTS, initial_message


def render_hero():
    st.title("Ask your data anything")
    st.markdown("Upload a file, ask in plain English and get charts and answers computed from your real numbers.")
    st.markdown(" ".join(f":gray-badge[{name}]" for name in FORMAT_CHIPS))
    with st.expander("Start here — a 60-second first run", expanded=True):
        st.markdown(
            "1. **Try the sample data** if you want a zero-setup tour.\n"
            "2. **Ask one of the starter questions** or describe the comparison you need.\n"
            "3. **Open Approach, Code and Output** to check how the answer was computed."
        )
        st.caption(
            "The shared demo key allows 15 questions per session. For anything sensitive, use a local deployment "
            "with your own key and read the security model before uploading data."
        )
        st.markdown(
            "[Read the security model](https://github.com/ayush-s-tomar/ai-data-analyst/blob/main/SECURITY.md) · "
            "[Report a bug](https://github.com/ayush-s-tomar/ai-data-analyst/issues/new/choose) · "
            "[Share demo feedback](https://github.com/ayush-s-tomar/ai-data-analyst/issues/new?template=demo_feedback.yml)"
        )


def render_steps():
    for col, (title, body) in zip(st.columns(len(STEPS)), STEPS):
        with col.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(body)


def auto_summary(client, df, subject):
    with st.spinner("Analyzing your data..."):
        try:
            return analyze_dataframe(client, df, hidden=sensitive_columns(df))
        except Exception as exc:  # noqa: BLE001 - the dataset should still open when the summary fails
            reason = describe_error(exc)["text"]
            return f"{subject} loaded, but the automatic summary is unavailable: {reason}"


def start_session(df, filename, summary):
    st.session_state.df = df
    st.session_state.filename = filename
    st.session_state.filetype = os.path.splitext(filename)[1].lstrip(".").upper() or "FILE"
    st.session_state.messages = [initial_message(summary)]
    st.rerun()


def read_upload(uploaded):
    data = uploaded.getvalue()
    try:
        sources = list_sources(data, uploaded.name)
    except Exception:  # noqa: BLE001 - fall back to the default reader
        sources = []
    chosen = None
    if len(sources) > 1:
        chosen = st.selectbox("This file has several sheets or tables. Choose one:", sources)
        if not st.button("Load selected"):
            st.stop()
    with st.spinner("Reading your file..."):
        try:
            return read_file_to_df(data, uploaded.name, source=chosen)
        except Exception as exc:  # noqa: BLE001 - show any parse problem to the user
            st.error(f"Could not read this file: {exc}")
            st.stop()


def render_upload(client):
    uploaded = st.file_uploader(
        "Drop your own file here",
        type=[e.lstrip(".") for e in SUPPORTED_EXTENSIONS],
        help=f"CSV, Excel, TSV, JSON, PDF, Parquet, XML, SQLite, ODS, Feather (max {MAX_FILE_MB} MB)",
    )
    st.caption("Privacy: column names, data types, summary statistics and the first rows of your file are sent to "
               "Groq's API to answer your questions. Columns you mask stay hidden. "
               "Don't upload sensitive data to the public demo.")
    if uploaded is not None:
        df = read_upload(uploaded)
        start_session(df, uploaded.name, auto_summary(client, df, "Your file"))


def render_sample(client):
    with st.container(border=True):
        st.markdown("**No file handy?**")
        st.caption("Try a 120-row sales dataset with regions, products and revenue.")
        if st.button("Try the sample sales data", type="primary", icon=":material/play_arrow:"):
            sample = sample_sales()
            start_session(sample, "sample_sales.csv", auto_summary(client, sample, "The sample"))
        st.caption("Good first questions: sales by region · monthly revenue trend · top 5 products")


def render_trust_row():
    st.divider()
    for col, point in zip(st.columns(len(TRUST_POINTS)), TRUST_POINTS):
        col.caption(point)
    st.caption(
        "Feedback helps prioritize fixes. Please use synthetic or redacted examples only; never post private data or API keys."
    )


def render_landing(client):
    render_hero()
    render_steps()
    st.divider()
    left, right = st.columns([3, 2])
    with left:
        render_upload(client)
    with right:
        render_sample(client)
    render_trust_row()
