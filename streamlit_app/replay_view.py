"""Replay a saved analysis: upload the JSON file and re-ask its questions one by one."""
import streamlit as st

from analysis_file import compatibility, loads


def render_replay(df):
    with st.expander("Replay a saved analysis"):
        st.caption("Upload an analysis file saved from this app. Only the questions are replayed, never any data.")
        uploaded = st.file_uploader("Analysis file (.json)", type=["json"], key="replay_file")
        if uploaded is None:
            return
        try:
            analysis = loads(uploaded.getvalue().decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            st.error(f"Could not read this analysis file: {exc}.")
            return
        questions = analysis["questions"]
        source = analysis["dataset"]["filename"] or "an earlier session"
        st.caption(f"{len(questions)} questions saved from {source}. Replaying uses that many of your questions.")
        missing = compatibility(analysis, df.columns)["missing"]
        if missing:
            st.warning("These columns from the saved analysis are not in the current data: " + ", ".join(missing[:8]))
        if st.button(f"Run {len(questions)} questions", icon=":material/play_arrow:"):
            st.session_state.replay_queue = list(questions)
            st.rerun()
