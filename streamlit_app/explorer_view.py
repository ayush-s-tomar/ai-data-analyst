"""Explore views: browse and inspect the data without calling the model."""
import streamlit as st

from export import EXCEL_MAX_ROWS, export_name, to_csv_bytes, to_excel_bytes
from explore import (MAX_VIEW_ROWS, column_stats, correlation_matrix, filter_frame, missing_by_column,
                     numeric_histogram, stats_table, top_correlations, top_values)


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
    render_export_buttons(view, query, shown)


def render_column_explorer(df):
    column = st.selectbox("Column", list(df.columns), key=f"explore_col_{st.session_state.filename}")
    series = df[column]
    stats = column_stats(series)
    a, b, c, d = st.columns(4)
    a.metric("Type", stats["type"])
    b.metric("Unique values", f"{stats['unique']:,}")
    c.metric("Missing", f"{stats['missing']:,}")
    d.metric(stats["headline"][0], stats["headline"][1])
    if stats["type"] == "number" and "mean" in stats:
        st.caption("Distribution: values grouped into 20 bins")
        st.bar_chart(numeric_histogram(series))
        st.dataframe(stats_table(stats), hide_index=True)
    else:
        st.caption("Most common values")
        st.dataframe(top_values(series), hide_index=True,
                     column_config={"Share": st.column_config.ProgressColumn(
                         "Share of rows", min_value=0, max_value=100, format="%.1f%%")})


def render_missing(df):
    table = missing_by_column(df)
    if table.empty:
        st.success("No missing values in this dataset.")
        return
    st.caption(f"{len(table)} of {len(df.columns)} columns have missing values.")
    st.dataframe(table, hide_index=True,
                 column_config={"Percent": st.column_config.ProgressColumn(
                     "Share of rows missing", min_value=0, max_value=100, format="%.1f%%")})


def render_correlations(df):
    corr = correlation_matrix(df)
    if corr.empty:
        st.info("Correlations need at least two numeric columns that vary.")
        return
    st.dataframe(corr.style.background_gradient(cmap="RdBu", vmin=-1, vmax=1).format("{:.2f}"))
    st.markdown("**Strongest relationships**")
    for line in top_correlations(corr):
        st.markdown(f"- {line}")
    st.caption("Correlation shows that two columns move together, not that one causes the other.")


def render_explore_view(df):
    columns_tab, missing_tab, corr_tab = st.tabs(["Column explorer", "Missing values", "Correlations"])
    with columns_tab:
        render_column_explorer(df)
    with missing_tab:
        render_missing(df)
    with corr_tab:
        render_correlations(df)


def render_export_buttons(view, query, shown):
    key = "|".join([str(st.session_state.filename), query or "", str(len(view)), ",".join(map(str, shown))])
    base = export_name(st.session_state.filename, "data")
    left, right = st.columns(2)
    left.download_button("Download CSV", to_csv_bytes(view), file_name=f"{base}.csv", mime="text/csv",
                         icon=":material/download:")
    if len(view) > EXCEL_MAX_ROWS:
        right.caption(f"Excel files hold at most {EXCEL_MAX_ROWS:,} rows. Use the CSV instead.")
        return
    if right.button("Prepare Excel file", icon=":material/table_view:"):
        st.session_state.excel_ready = (key, to_excel_bytes(view))
    ready = st.session_state.get("excel_ready")
    if ready and ready[0] == key:
        right.download_button("Download Excel", ready[1], file_name=f"{base}.xlsx", icon=":material/download:",
                              mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
