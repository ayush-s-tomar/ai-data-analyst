from ui_helpers import ANALYSIS_STEPS, APP_CSS


def test_the_loading_steps_describe_the_real_pipeline():
    assert len(ANALYSIS_STEPS) == 3
    assert all(step and step.isascii() for step in ANALYSIS_STEPS)


def test_the_stylesheet_is_small_local_and_accessible():
    assert "<" not in APP_CSS and ">" in APP_CSS
    for forbidden in ("url(", "@import", "http", "javascript"):
        assert forbidden not in APP_CSS
    assert "focus-visible" in APP_CSS and "max-width: 640px" in APP_CSS
