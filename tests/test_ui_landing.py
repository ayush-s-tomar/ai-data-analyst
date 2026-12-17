from pathlib import Path

import pytest

from ui_kit import SUMMARY, find_button, make_app, metric_value

SECRETS = Path(__file__).resolve().parents[1] / "streamlit_app" / ".streamlit" / "secrets.toml"


def test_landing_screen_renders(monkeypatch):
    app = make_app(monkeypatch).run()
    assert not app.exception
    assert any("Ask your data anything" in title.value for title in app.title)
    assert find_button(app, "Try the sample sales data")


@pytest.mark.skipif(SECRETS.exists(), reason="a local secrets.toml would supply a key")
def test_missing_key_shows_a_clear_message(monkeypatch):
    app = make_app(monkeypatch, key=None).run()
    assert any("GROQ_API_KEY is not set" in error.value for error in app.error)


def test_sample_data_starts_a_session(monkeypatch):
    app = make_app(monkeypatch).run()
    find_button(app, "Try the sample sales data").click().run()
    assert not app.exception
    assert app.session_state["filename"] == "sample_sales.csv"
    assert app.session_state["messages"][0]["content"] == SUMMARY
    assert metric_value(app, "Rows") == "120"


def test_a_failed_summary_still_opens_the_workspace(monkeypatch):
    app = make_app(monkeypatch).run()
    from ui_kit import FakeGroq
    FakeGroq.state.fail = True
    find_button(app, "Try the sample sales data").click().run()
    assert not app.exception
    assert "automatic summary is unavailable" in app.session_state["messages"][0]["content"]
