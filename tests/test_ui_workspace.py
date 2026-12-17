import pandas as pd

from limits import FREE_QUESTIONS_PER_SESSION
from sample_data import sample_sales
from ui_helpers import is_error
from ui_kit import EXPLANATION, FakeGroq, captions, find_button, make_app, metric_value, workspace_session


def seeded(monkeypatch, **kwargs):
    return make_app(monkeypatch, workspace_session(**kwargs)).run()


def ask(app, question="Total revenue?"):
    app.chat_input[0].set_value(question).run()
    return app


def roles(app):
    return [m["role"] for m in app.session_state["messages"]]


# ------------------------------------------------------------------ header and sidebar
def test_workspace_header_and_usage_meter(monkeypatch):
    app = seeded(monkeypatch)
    assert not app.exception
    assert metric_value(app, "Rows") == "120" and metric_value(app, "Columns") == "6"
    assert any("sample_sales.csv" in sub.value for sub in app.subheader)
    assert f"{FREE_QUESTIONS_PER_SESSION} of {FREE_QUESTIONS_PER_SESSION} free questions left in this session" in captions(app)


def test_an_own_key_removes_the_question_limit(monkeypatch):
    app = seeded(monkeypatch)
    app.sidebar.text_input[0].set_value("my-own-key").run()
    assert "Using your own key: no question limit." in captions(app)


def test_new_file_returns_to_the_landing_screen(monkeypatch):
    app = seeded(monkeypatch)
    find_button(app, "New file").click().run()
    assert app.session_state["df"] is None
    assert any("Ask your data anything" in title.value for title in app.title)


# ------------------------------------------------------------------ chat
def test_asking_a_question_adds_an_answer(monkeypatch):
    app = ask(seeded(monkeypatch))
    assert not app.exception
    assert roles(app) == ["assistant", "user", "assistant"]
    answer = app.session_state["messages"][-1]
    assert answer["has_code"] and EXPLANATION in answer["content"]
    assert app.session_state["questions_asked"] == 1


def test_followup_ideas_appear_after_an_answer(monkeypatch):
    app = ask(seeded(monkeypatch))
    assert any(button.label.startswith("Break down revenue by") for button in app.button)


def test_regenerate_asks_again_and_counts_as_a_question(monkeypatch):
    app = ask(seeded(monkeypatch))
    find_button(app, "Regenerate").click().run()
    assert roles(app) == ["assistant", "user", "assistant"]
    assert app.session_state["questions_asked"] == 2


def test_clear_chat_keeps_only_the_summary(monkeypatch):
    app = ask(seeded(monkeypatch))
    find_button(app, "Clear chat").click().run()
    assert roles(app) == ["assistant"]


def test_the_free_limit_blocks_further_questions(monkeypatch):
    app = seeded(monkeypatch, questions_asked=FREE_QUESTIONS_PER_SESSION)
    ask(app)
    assert any("limited to" in warning.value for warning in app.warning)
    assert roles(app) == ["assistant"]


def test_a_failed_question_shows_a_friendly_error_keeps_the_quota_and_can_be_retried(monkeypatch):
    app = seeded(monkeypatch)
    FakeGroq.state.fail = True
    ask(app)
    assert not app.exception
    assert is_error(app.session_state["messages"][-1])
    assert app.session_state["questions_asked"] == 0
    assert any("Something unexpected went wrong" in warning.value for warning in app.warning)
    FakeGroq.state.fail = False
    find_button(app, "Try again").click().run()
    assert roles(app) == ["assistant", "user", "assistant"]
    assert not is_error(app.session_state["messages"][-1])
    assert app.session_state["questions_asked"] == 1


# ------------------------------------------------------------------ data, explore, cleaning
def test_data_view_search_filters_rows(monkeypatch):
    app = seeded(monkeypatch, view="Data")
    assert not app.exception
    app.text_input(key="data_query").set_value("West").run()
    expected = int((sample_sales()["region"] == "West").sum())
    assert any(f"{expected:,} of 120 rows match" in text for text in captions(app))


def test_explore_view_shows_its_three_tabs(monkeypatch):
    app = seeded(monkeypatch, view="Explore")
    assert not app.exception
    labels = [tab.label for tab in app.tabs]
    for expected in ("Column explorer", "Missing values", "Correlations"):
        assert expected in labels


def test_cleaning_removes_duplicates_and_undo_restores_them(monkeypatch):
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    app = make_app(monkeypatch, workspace_session(df=df, filename="t.csv", view="Data")).run()
    find_button(app, "Remove 1 duplicate rows").click().run()
    assert len(app.session_state["df"]) == 2
    find_button(app, "Undo: removed 1 duplicate rows").click().run()
    assert len(app.session_state["df"]) == 3


def test_cleaning_adds_a_note_to_an_existing_chat(monkeypatch):
    df = pd.DataFrame({"revenue": [10, 10, 20], "region": ["N", "N", "S"]})
    app = make_app(monkeypatch, workspace_session(df=df, filename="t.csv")).run()
    ask(app)
    app.session_state["view"] = "Data"
    app.run()
    find_button(app, "Remove 1 duplicate rows").click().run()
    assert app.session_state["messages"][-1]["content"].startswith("Data changed:")


# ------------------------------------------------------------------ dashboard
def test_pinning_an_answer_shows_it_on_the_dashboard(monkeypatch):
    app = ask(seeded(monkeypatch))
    find_button(app, "Pin to dashboard").click().run()
    pins = app.session_state["pins"]
    assert len(pins) == 1 and pins[0]["question"] == "Total revenue?"
    app.session_state["view"] = "Dashboard"
    app.run()
    assert not app.exception
    assert any("Total revenue?" in markdown.value for markdown in app.markdown)


def test_a_saved_analysis_is_replayed_question_by_question(monkeypatch):
    app = make_app(monkeypatch, workspace_session(replay_queue=["Total revenue?", "Average units?"])).run()
    assert not app.exception
    assert roles(app) == ["assistant", "user", "assistant", "user", "assistant"]
    assert app.session_state["questions_asked"] == 2
    assert [m["content"] for m in app.session_state["messages"] if m["role"] == "user"] == ["Total revenue?", "Average units?"]


def test_replay_stops_when_a_question_fails(monkeypatch):
    app = make_app(monkeypatch, workspace_session(replay_queue=["Total revenue?", "Average units?"]))
    FakeGroq.state.fail = True
    app.run()
    assert roles(app) == ["assistant", "user", "assistant"]
    assert is_error(app.session_state["messages"][-1])
    assert app.session_state["questions_asked"] == 0
    assert not app.session_state["replay_queue"]
