from dashboard import MAX_PINS, add_pin, build_dashboard_html, is_pinned, make_pin, remove_pin


def test_pins_are_added_once_and_capped():
    pins = []
    pin = make_pin("Total revenue?", "It is 60.", [])
    assert add_pin(pins, pin) == "added"
    assert add_pin(pins, make_pin("Total revenue?", "It is 60.", [])) == "duplicate"
    assert is_pinned(pins, pin)
    for i in range(MAX_PINS):
        status = add_pin(pins, make_pin(f"q{i}", "s", []))
    assert status == "full" and len(pins) == MAX_PINS


def test_remove_pin_ignores_bad_indexes():
    pins = [make_pin("q", "s", [])]
    remove_pin(pins, 5)
    remove_pin(pins, -1)
    assert len(pins) == 1
    remove_pin(pins, 0)
    assert pins == []


def test_empty_question_gets_a_default_title():
    assert make_pin("  ", "s", None)["question"] == "Analysis"


def test_dashboard_html_escapes_text_and_embeds_charts():
    pins = [make_pin("<script>alert(1)</script>", "a < b & c", [b"\x89PNG"])]
    page = build_dashboard_html("<b>file</b>.csv", pins)
    assert "<script>" not in page and "&lt;script&gt;" in page
    assert "a &lt; b &amp; c" in page and "&lt;b&gt;file&lt;/b&gt;.csv" in page
    assert "data:image/png;base64," in page and page.startswith("<!DOCTYPE html>")
