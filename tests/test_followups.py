import pandas as pd

from followups import suggest_followups
from sample_data import sample_sales
from ui_helpers import ERROR_PREFIX, assistant_message, error_message, initial_message, last_exchange, user_message

ANSWER = {"content": "x", "charts": [], "code_output": "", "code_error": None, "has_code": True}


def test_followups_use_the_columns_and_skip_what_was_asked():
    df = sample_sales()
    ideas = suggest_followups(df, "Show total revenue by region", [])
    assert ideas == ["Break down revenue by product",
                     "Show how revenue changes over time",
                     "Are there outliers in revenue?"]
    again = suggest_followups(df, "Show total revenue by region", ["Break down revenue by product"])
    assert "Break down revenue by product" not in again


def test_followups_skip_topics_the_question_already_covers():
    ideas = suggest_followups(sample_sales(), "Show the revenue trend over time and any outliers", [], limit=10)
    assert not any("over time" in i or "outliers" in i for i in ideas)


def test_followups_are_empty_without_numeric_columns():
    assert suggest_followups(pd.DataFrame({"a": ["x", "y"]}), "q", []) == []


def test_last_exchange_requires_a_normal_answer():
    msgs = [initial_message("s"), user_message("q"), assistant_message(ANSWER)]
    assert last_exchange(msgs)[0] == "q"
    assert last_exchange(msgs[:2]) is None
    assert last_exchange(msgs[:2] + [error_message("boom")]) is None
    assert ERROR_PREFIX.strip() in error_message("boom")["content"]
