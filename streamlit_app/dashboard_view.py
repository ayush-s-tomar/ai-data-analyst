"""Session dashboard: pin answers from the chat, review them together and download them."""
import streamlit as st

from dashboard import add_pin, build_dashboard_html, is_pinned, make_pin, remove_pin


def _pins():
    return st.session_state.setdefault("pins", [])


def clear_dashboard():
    st.session_state.pop("pins", None)


def render_pin_button(index, summary, msg):
    messages = st.session_state.messages
    question = messages[index - 1]["content"] if index > 0 and messages[index - 1]["role"] == "user" else "Analysis"
    pin = make_pin(question, summary, msg.get("charts", []))
    pins = _pins()
    if is_pinned(pins, pin):
        st.caption("Pinned to the dashboard")
        return
    if st.button("Pin to dashboard", key=f"pin-{index}", icon=":material/push_pin:"):
        if add_pin(pins, pin) == "full":
            st.warning("The dashboard is full. Remove a pin first.")
        else:
            st.rerun()


def render_dashboard():
    pins = _pins()
    if not pins:
        st.info("Nothing pinned yet. Use Pin to dashboard under any answer in the chat.")
        return
    st.download_button("Download dashboard (.html)", build_dashboard_html(st.session_state.filename, pins),
                       file_name="dashboard.html", mime="text/html", icon=":material/download:")
    columns = st.columns(2)
    for i, pin in enumerate(pins):
        with columns[i % 2].container(border=True):
            st.markdown(f"**{pin['question']}**")
            st.markdown(pin["summary"])
            for number, chart in enumerate(pin["charts"], 1):
                st.image(chart, caption=f"Chart {number}: {pin['question']}")
            if st.button("Remove", key=f"unpin-{i}", icon=":material/close:"):
                remove_pin(pins, i)
                st.rerun()
