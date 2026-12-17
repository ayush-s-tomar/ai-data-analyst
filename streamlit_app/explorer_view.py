"""Explore views: browse and inspect the data without calling the model."""
import streamlit as st

from explore import MAX_VIEW_ROWS, filter_frame


def render_data_view(df):
    left, right = st.columns([2, 3])
    query = left.text_input("Search all columns", key="data_query", placeholder="Type a value, for example West")
    shown = right.multiselect("Columns to show", list(df.columns), default=list(df.columns),
                              key=f"data_cols_{st.session_state.filename}")
    if not shown:
        st.info("Pick at least one column to show.")
        return
    view = filter_frame(df, shown, query)
    st.caption(f"{len(view):,} of {len(df):,} rows match. Showing the first {min(len(view), MAX_VIEW_ROWS):,}.")
    st.dataframe(view.head(MAX_VIEW_ROWS), height=460)
