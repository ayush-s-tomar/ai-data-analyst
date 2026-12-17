from ui_kit import FakeGroq, captions, make_app, workspace_session


def asked(monkeypatch, explanation=None):
    app = make_app(monkeypatch, workspace_session()).run()
    if explanation:
        FakeGroq.state.explanation = explanation
    app.chat_input[0].set_value("Total revenue?").run()
    return app


def test_figures_that_match_the_output_are_confirmed(monkeypatch):
    app = asked(monkeypatch)
    assert not app.exception
    assert any("Figures checked against the printed output: 1 of 1 found" in text for text in captions(app))


def test_a_figure_missing_from_the_output_is_flagged(monkeypatch):
    app = asked(monkeypatch, "Total revenue is 61,234 across 3 regions.")
    assert not app.exception
    assert any("Figures not found in the printed output: 61,234" in text for text in captions(app))


def test_the_columns_an_answer_used_are_listed(monkeypatch):
    app = asked(monkeypatch)
    assert "Columns used: revenue" in " ".join(captions(app))
