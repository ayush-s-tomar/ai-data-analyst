"""Workspace screen: dataset header, sidebar panels and the chat."""
import logging

import streamlit as st

from analyst import MAX_HISTORY_MESSAGES, answer_question, clean_markdown
from analysis_file import build_analysis, dumps
from cache import AnswerCache, make_key
from errors import describe_error
from provenance import columns_used
from replay_view import render_replay
from verify import check_figures
from version import __version__
from cleaning_view import apply_cleaning, clear_cleaning_state, render_cleaning_panel
from dashboard_view import clear_dashboard, render_dashboard, render_pin_button
from explorer_view import render_data_view, render_explore_view
from followups import suggest_followups
from file_readers import clean_numeric_text, data_quality, numeric_profile, sensitive_columns
from limits import FREE_QUESTIONS_PER_SESSION, allowed, clean_question, questions_left
from report import build_report
from scriptexport import build_script
from telemetry import timed_answer
from ui_helpers import (ANALYSIS_STEPS, ERROR_PREFIX, api_history, assistant_message, clear_conversation, column_summary, dataset_card, error_message,
                        is_error, last_exchange, split_answer, suggest_questions, user_message)

HIDE_HELP = "Selected columns keep their names and types in the prompt, but their values are replaced by <hidden>."


VIEWS = ["Chat", "Data", "Explore", "Dashboard"]


log = logging.getLogger("ada")


def reset_session():
    st.session_state.df = None
    st.session_state.filename = None
    st.session_state.filetype = None
    st.session_state.messages = []
    clear_cleaning_state()
    clear_dashboard()
    st.session_state.pop("replay_queue", None)


def asked_something():
    return any(m["role"] == "user" for m in st.session_state.messages)


# ---------------------------------------------------------------- header
def render_header(df):
    info = dataset_card(df, st.session_state.filename, st.session_state.filetype)
    with st.container(border=True):
        left, right = st.columns([5, 1], vertical_alignment="center")
        left.subheader(info["filename"])
        left.caption(f"{info['filetype']} file")
        if right.button("New file", icon=":material/upload_file:"):
            reset_session()
            st.rerun()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Rows", f"{info['rows']:,}")
        m2.metric("Columns", info["columns"])
        m3.metric("Missing cells", f"{info['missing_pct']}%")
        m4.metric("Number / text columns", f"{info['numeric_columns']} / {info['text_columns']}")


# ---------------------------------------------------------------- sidebar
def render_privacy(df):
    return st.multiselect("Hide values from the AI", list(df.columns), default=sensitive_columns(df),
                          key=f"hidden_{st.session_state.filename}", help=HIDE_HELP)


def render_columns(df):
    with st.expander("Columns"):
        st.dataframe(column_summary(df), hide_index=True)
    profile = numeric_profile(df)
    if not profile.empty:
        with st.expander("Numeric profile"):
            st.dataframe(profile)


def render_data_health(df):
    quality = data_quality(df)
    with st.expander("Data health"):
        left, right = st.columns(2)
        left.metric("Duplicate rows", quality["duplicate_rows"])
        right.metric("Missing cells", quality["missing_cells"])
        if quality["columns_with_missing"]:
            st.caption("Missing values: " + ", ".join(f"{k} ({v})" for k, v in quality["columns_with_missing"].items()))
        if quality["numbers_stored_as_text"]:
            st.caption("Numbers stored as text: " + ", ".join(quality["numbers_stored_as_text"]))
            if st.button("Convert them to numbers"):
                apply_cleaning("converted text numbers to numbers",
                               clean_numeric_text(df, quality["numbers_stored_as_text"]))


def render_exports():
    if not asked_something():
        return
    st.subheader("Export")
    messages = st.session_state.messages
    filename = st.session_state.filename
    st.download_button("Download report (.md)", build_report(filename, messages),
                       file_name="analysis-report.md", mime="text/markdown", icon=":material/description:")
    st.download_button("Download code (.py)", build_script(filename, messages),
                       file_name="analysis.py", mime="text/x-python", icon=":material/code:")
    st.download_button("Download analysis (.json)",
                       dumps(build_analysis(filename, st.session_state.df.columns, messages, __version__)),
                       file_name="analysis.json", mime="application/json", icon=":material/save:")


def render_memory():
    user_msgs = [m for m in st.session_state.messages if m["role"] == "user"]
    with st.expander("Session memory", expanded=bool(user_msgs)):
        if not user_msgs:
            st.caption("Ask your first question to start building memory")
        for i, m in enumerate(user_msgs, 1):
            text = m["content"]
            st.caption(f"{i}. {text[:45] + '...' if len(text) > 45 else text}")


def render_usage(using_own_key):
    st.subheader("Usage")
    left = questions_left(st.session_state.questions_asked, using_own_key)
    if left is None:
        st.caption("Using your own key: no question limit.")
        return
    st.progress(min(st.session_state.questions_asked / FREE_QUESTIONS_PER_SESSION, 1.0))
    st.caption(f"{left} of {FREE_QUESTIONS_PER_SESSION} free questions left in this session")


def render_sidebar(df, using_own_key):
    with st.sidebar:
        render_usage(using_own_key)
        st.subheader("Dataset")
        hidden = render_privacy(df)
        render_columns(df)
        render_data_health(df)
        render_exports()
        render_memory()
    return hidden


# ---------------------------------------------------------------- chat
def render_error(index, msg):
    st.warning(msg["content"][len(ERROR_PREFIX):], icon=":material/error:")
    if msg.get("retry") and index == len(st.session_state.messages) - 1:
        if st.button("Try again", key=f"retry-{index}", icon=":material/refresh:"):
            st.session_state.retry_requested = True
            st.rerun()


def render_figure_check(parts, msg, question):
    df = st.session_state.df
    result = check_figures(parts["summary"], msg.get("code_output", ""), question, parts["code"], (len(df), len(df.columns)))
    if not result["checked"]:
        return
    total, missing = result["total"], result["unverified"]
    if missing:
        st.caption(":material/report: Figures not found in the printed output: " + ", ".join(missing[:6])
                   + f". Check them in the Output tab ({total - len(missing)} of {total} found).")
    else:
        st.caption(f":material/fact_check: Figures checked against the printed output: {total} of {total} found (rounding allowed).")


def render_trust_strip(index, parts, msg):
    messages = st.session_state.messages
    question = messages[index - 1]["content"] if index > 0 and messages[index - 1]["role"] == "user" else ""
    used = columns_used(parts["code"], st.session_state.df.columns)
    if used:
        st.caption(":material/view_column: Columns used: " + ", ".join(used))
    render_figure_check(parts, msg, question)


def render_charts(index, msg):
    for i, chart_bytes in enumerate(msg.get("charts", [])):
        st.image(chart_bytes, caption=f"Chart {i + 1} for this answer")
        st.download_button("Download chart", chart_bytes, file_name=f"chart-{index}-{i + 1}.png",
                           mime="image/png", key=f"dl-{index}-{i}", icon=":material/download:")


def render_answer_details(parts, msg):
    approach, code, output = st.tabs(["Approach", "Code", "Output"])
    with approach:
        st.markdown(parts["analysis"] or "Computed the answer from your data.")
        st.caption("Code ran in an isolated, time-limited process with restricted imports.")
    with code:
        if parts["code"]:
            st.code(parts["code"], language="python")
        else:
            st.caption("No code was produced.")
    with output:
        if msg.get("code_error"):
            st.warning("The code hit an error.")
            st.text(msg["code_error"])
        if msg.get("code_output"):
            st.text(msg["code_output"])
        elif not msg.get("code_error"):
            st.caption("Nothing was printed. The answer is in the chart.")


def render_message(index, msg):
    avatar = ":material/smart_toy:" if msg["role"] == "assistant" else ":material/person:"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg.get("is_initial"):
            st.caption("Initial analysis")
        if is_error(msg):
            render_error(index, msg)
            return
        if msg["role"] != "assistant" or not msg.get("has_code"):
            st.markdown(clean_markdown(msg["content"]))
            return
        parts = split_answer(msg["content"])
        st.markdown(clean_markdown(parts["summary"]))
        render_trust_strip(index, parts, msg)
        render_charts(index, msg)
        render_answer_details(parts, msg)
        render_pin_button(index, parts["summary"], msg)


def render_starters(df):
    st.caption("Try asking:")
    ideas = suggest_questions(df)
    for col, idea in zip(st.columns(len(ideas)), ideas):
        if col.button(idea, key=f"sugg-{idea}"):
            st.session_state.pending_question = idea
            st.rerun()


def render_followups(df):
    exchange = last_exchange(st.session_state.messages)
    if exchange is None:
        return
    question, _answer = exchange
    asked = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
    ideas = suggest_followups(df, question, asked)
    if not ideas:
        return
    st.caption("Follow-up ideas:")
    for col, idea in zip(st.columns(len(ideas)), ideas):
        if col.button(idea, key=f"follow-{len(st.session_state.messages)}-{idea}"):
            st.session_state.pending_question = idea
            st.rerun()


def render_actions(client, df, hidden, using_own_key):
    exchange = last_exchange(st.session_state.messages)
    left, middle, _spare = st.columns([1, 1, 3])
    if exchange and left.button("Regenerate", icon=":material/refresh:",
                                help="Ask the same question again for a fresh answer. Counts as a question."):
        if allowed(st.session_state.questions_asked, using_own_key):
            question, _answer = exchange
            del st.session_state.messages[-2:]
            cache = st.session_state.get("answer_cache")
            if cache is not None:
                cache.discard(make_key(df, question, hidden))
            run_question(client, question, df, hidden)
        else:
            st.warning(f"The shared demo key is limited to {FREE_QUESTIONS_PER_SESSION} questions per session. "
                       "Paste your own free Groq key in the sidebar to continue.")
    if middle.button("Clear chat", icon=":material/delete:", help="Remove the conversation but keep the dataset."):
        st.session_state.messages = clear_conversation(st.session_state.messages)
        st.session_state.pop("answer_cache", None)
        st.rerun()


def render_memory_note():
    total = len(st.session_state.messages)
    remembered = min(total, MAX_HISTORY_MESSAGES)
    note = " Long chat: older messages are dropped, consider starting a new session." if total > MAX_HISTORY_MESSAGES else ""
    st.caption(f"The AI sees your last {remembered} message(s). Ask follow-up questions naturally.{note}")


def next_question(using_own_key):
    question = st.chat_input("Ask a question about your data...")
    pending = st.session_state.pop("pending_question", None)
    question = clean_question(question or pending) or None
    if question and not allowed(st.session_state.questions_asked, using_own_key):
        st.warning(f"The shared demo key is limited to {FREE_QUESTIONS_PER_SESSION} questions per session. "
                   "Paste your own free Groq key in the sidebar to continue.")
        return None
    return question


def cached_answer(client, question, df, history, hidden):
    cache = st.session_state.setdefault("answer_cache", AnswerCache())
    key = make_key(df, question, hidden)
    result = None if history else cache.get(key)
    if result is None:
        result = timed_answer(answer_question, client, question, df, history, hidden=hidden)
        if not history and not result["code_error"]:
            cache.put(key, result)
    return result


def show_limit_warning():
    st.warning(f"The shared demo key is limited to {FREE_QUESTIONS_PER_SESSION} questions per session. "
               "Paste your own free Groq key in the sidebar to continue.")


def attempt_answer(client, question, df, history, hidden):
    """Run the question and return the chat message to show: an answer, or a friendly error."""
    try:
        return assistant_message(cached_answer(client, question, df, history, hidden))
    except Exception as exc:  # noqa: BLE001 - visitors should never see a raw traceback
        info = describe_error(exc)
        log.warning("answer failed error=%s kind=%s", type(exc).__name__, info["kind"])
        return error_message(info["text"], retry=question if info["retryable"] else None)


def run_question(client, question, df, hidden):
    history = api_history(st.session_state.messages)
    st.session_state.messages.append(user_message(question))
    with st.status("Analyzing your question...", expanded=True) as status:
        st.markdown("**What happens next**\n" + "\n".join(f"{n}. {step}" for n, step in enumerate(ANALYSIS_STEPS, 1)))
        st.caption("This usually takes 5 to 20 seconds.")
        outcome = attempt_answer(client, question, df, history, hidden)
        failed = is_error(outcome)
        status.update(label="Something went wrong" if failed else "Done",
                      state="error" if failed else "complete", expanded=False)
    st.session_state.messages.append(outcome)
    if not failed:
        st.session_state.questions_asked += 1
    st.rerun()


def retry_last(client, df, hidden, using_own_key):
    messages = st.session_state.messages
    if len(messages) < 2 or not messages[-1].get("retry"):
        return
    if not allowed(st.session_state.questions_asked, using_own_key):
        show_limit_warning()
        return
    question = messages[-1]["retry"]
    del messages[-2:]
    run_question(client, question, df, hidden)


def next_replay_question(using_own_key):
    queue = st.session_state.get("replay_queue")
    if not queue:
        return None
    messages = st.session_state.messages
    if messages and is_error(messages[-1]):
        st.session_state.replay_queue = []
        return None
    if not allowed(st.session_state.questions_asked, using_own_key):
        st.session_state.replay_queue = []
        show_limit_warning()
        return None
    st.caption(f"Replaying saved questions: {len(queue)} left.")
    return queue.pop(0)


def render_chat(client, df, hidden, using_own_key):
    for index, msg in enumerate(st.session_state.messages):
        render_message(index, msg)
    if st.session_state.pop("retry_requested", False):
        retry_last(client, df, hidden, using_own_key)
    if len(st.session_state.messages) <= 1:
        render_replay(df)
        render_starters(df)
    else:
        render_followups(df)
        render_actions(client, df, hidden, using_own_key)
        render_memory_note()
    question = next_question(using_own_key) or next_replay_question(using_own_key)
    if question:
        run_question(client, question, df, hidden)


def render_workspace(client, using_own_key):
    df = st.session_state.df
    render_header(df)
    hidden = render_sidebar(df, using_own_key)
    st.session_state.setdefault("view", "Chat")
    view = st.segmented_control("View", VIEWS, key="view", label_visibility="collapsed") or "Chat"
    if view == "Data":
        render_cleaning_panel(df)
        render_data_view(df)
    elif view == "Explore":
        render_explore_view(df)
    elif view == "Dashboard":
        render_dashboard()
    else:
        render_chat(client, df, hidden, using_own_key)
