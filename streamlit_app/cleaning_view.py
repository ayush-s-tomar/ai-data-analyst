"""Cleaning actions with undo, shown above the data table."""
import streamlit as st

from cleaning import (CleaningHistory, count_duplicates, drop_duplicate_rows, drop_missing_rows, fill_missing,
                      fill_options, trim_text)
from ui_helpers import assistant_message


def _history():
    return st.session_state.setdefault("clean_history", CleaningHistory())


def clear_cleaning_state():
    st.session_state.pop("clean_history", None)


def note_change(text):
    """Tell the chat (and the model) that earlier answers used different data."""
    if any(m["role"] == "user" for m in st.session_state.messages):
        note = f"Data changed: {text}. Answers above used the previous version of the data."
        st.session_state.messages.append(assistant_message(
            {"content": note, "charts": [], "code_output": "", "code_error": None, "has_code": False}))


def apply_cleaning(description, new_df):
    _history().push(description, st.session_state.df)
    st.session_state.df = new_df
    note_change(description)
    st.rerun()


def undo_last():
    entry = _history().undo()
    if entry:
        description, previous = entry
        st.session_state.df = previous
        note_change(f"undid '{description}'")
        st.rerun()


def reset_to_original():
    history = _history()
    if history.original is not None:
        st.session_state.df = history.original
        history.clear()
        note_change("restored the original data")
        st.rerun()


def render_missing_tools(df):
    with_missing = [c for c in df.columns if df[c].isna().any()]
    if not with_missing:
        st.caption("No missing values to fix.")
        return
    column = st.selectbox("Column with missing values", with_missing, key=f"clean_col_{st.session_state.filename}")
    strategy = st.selectbox("Fill with", fill_options(df[column]), key=f"clean_fill_{column}")
    fill_col, drop_col = st.columns(2)
    if fill_col.button("Fill missing values"):
        new_df, changed = fill_missing(df, column, strategy)
        if changed:
            apply_cleaning(f"filled {changed:,} missing values in '{column}' with {strategy.lower()}", new_df)
        st.info("Nothing could be filled in that column.")
    if drop_col.button("Drop rows missing it"):
        new_df, removed = drop_missing_rows(df, column)
        apply_cleaning(f"dropped {removed:,} rows with no '{column}'", new_df)


def render_undo_tools():
    history = _history()
    if not history.can_undo:
        return
    undo_col, reset_col = st.columns(2)
    if undo_col.button(f"Undo: {history.last_description}", icon=":material/undo:"):
        undo_last()
    if reset_col.button("Restore original data", icon=":material/restart_alt:"):
        reset_to_original()


def render_cleaning_panel(df):
    history = _history()
    with st.expander("Clean this data", expanded=history.can_undo):
        st.caption(f"{len(df):,} rows now. Every change can be undone, and the chat is told when the data changes.")
        duplicates = count_duplicates(df)
        dup_col, trim_col = st.columns(2)
        if dup_col.button(f"Remove {duplicates:,} duplicate rows", disabled=duplicates == 0):
            new_df, removed = drop_duplicate_rows(df)
            apply_cleaning(f"removed {removed:,} duplicate rows", new_df)
        if trim_col.button("Trim extra spaces in text"):
            new_df, changed = trim_text(df)
            if changed:
                apply_cleaning(f"trimmed spaces in {changed:,} cells", new_df)
            st.info("No extra spaces found.")
        render_missing_tools(df)
        render_undo_tools()
