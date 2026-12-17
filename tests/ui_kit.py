"""Helpers for headless UI tests: fake AI functions and AppTest shortcuts. No test here calls the real model."""
from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

from sample_data import sample_sales
from ui_helpers import initial_message

APP = Path(__file__).resolve().parents[1] / "streamlit_app" / "streamlit_app.py"
SUMMARY = "Fake summary of the dataset."
EXPLANATION = "Total revenue is 60."
CODE = "print(df['revenue'].sum())"


class FakeState:
    def __init__(self):
        self.fail = False
        self.calls = 0
        self.explanation = EXPLANATION


class FakeGroq:
    """Stands in for groq.Groq so no real client is ever built. `state` lets a test make the AI fail."""
    state = FakeState()

    def __init__(self, api_key=None, **kwargs):
        self.api_key = api_key


def fake_analyze_dataframe(client, df, hidden=()):
    state = FakeGroq.state
    state.calls += 1
    if state.fail:
        raise RuntimeError("boom")
    return SUMMARY


def fake_answer_question(client, question, df, history, hidden=()):
    state = FakeGroq.state
    state.calls += 1
    if state.fail:
        raise RuntimeError("boom")
    content = (f"**Analysis:** Sum the revenue.\n\n```python\n{CODE}\n```\n\n"
               f"**Interpretation:**\n{state.explanation}")
    return {"content": content, "charts": [], "code_output": "60\n", "code_error": None, "has_code": True}


def make_app(monkeypatch, session=None, key="test-key"):
    """An AppTest for the real app with the AI replaced by fakes. `session` pre-fills session state."""
    if key is None:
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
    else:
        monkeypatch.setenv("GROQ_API_KEY", key)
    FakeGroq.state = FakeState()
    monkeypatch.setattr("groq.Groq", FakeGroq)
    monkeypatch.setattr("landing.analyze_dataframe", fake_analyze_dataframe)
    monkeypatch.setattr("workspace.answer_question", fake_answer_question)
    app = AppTest.from_file(str(APP), default_timeout=60)
    for name, value in (session or {}).items():
        app.session_state[name] = value
    return app


def workspace_session(df=None, filename="sample_sales.csv", **extra):
    """Session state that opens the app straight on the workspace."""
    frame = sample_sales() if df is None else df
    state = {"df": frame, "filename": filename, "filetype": "CSV", "messages": [initial_message(SUMMARY)]}
    state.update(extra)
    return state


def find_button(app, label_start):
    buttons = list(app.button) + list(app.sidebar.button)
    for button in buttons:
        if button.label.startswith(label_start):
            return button
    raise AssertionError(f"no button starting with {label_start!r}; found {[b.label for b in buttons]}")


def metric_value(app, label):
    metrics = list(app.metric) + list(app.sidebar.metric)
    for metric in metrics:
        if metric.label == label:
            return metric.value
    raise AssertionError(f"no metric {label!r}; found {[m.label for m in metrics]}")


def captions(app):
    return [c.value for c in list(app.caption) + list(app.sidebar.caption)]
