import pandas as pd

from sample_data import sample_sales
from ui_helpers import (ERROR_PREFIX, STEPS, TRUST_POINTS, api_history, assistant_message, column_summary,
                        dataset_card, error_message, human_dtype, initial_message, suggest_questions,
                        user_message)


def test_human_dtype_labels():
    df = pd.DataFrame({"n": [1, 2, 3], "t": ["a", "b", "c"],
                       "d": pd.to_datetime(["2024-01-01"] * 3), "b": [True, False, True]})
    assert [human_dtype(df[c]) for c in df.columns] == ["number", "text", "date", "yes/no"]


def test_column_summary_counts_unique_and_missing():
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "y", "y"]})
    summary = column_summary(df)
    assert summary["Column"].tolist() == ["a", "b"]
    assert summary["Unique"].tolist() == [1, 2]
    assert summary["Missing"].tolist() == [1, 0]


def test_column_summary_survives_unhashable_cells():
    assert column_summary(pd.DataFrame({"x": [[1], [2]]}))["Unique"].tolist() == [2]


def test_dataset_card_numbers():
    df = pd.DataFrame({"a": [1, None], "b": ["x", "y"]})
    card = dataset_card(df, "f.csv", "CSV")
    assert card["rows"] == 2 and card["columns"] == 2
    assert card["missing_cells"] == 1 and card["missing_pct"] == 25.0
    assert card["numeric_columns"] == 1 and card["text_columns"] == 1


def test_dataset_card_handles_an_empty_frame():
    assert dataset_card(pd.DataFrame(), "f.csv", "CSV")["missing_pct"] == 0.0


def test_suggestions_come_from_the_columns():
    ideas = suggest_questions(sample_sales())
    assert "bar chart" in ideas[0] and len(ideas) <= 5
    assert ideas[-1].startswith("Summarise")


def test_message_builders_share_one_shape():
    result = {"content": "hi", "charts": [b"x"], "code_output": "1", "code_error": None, "has_code": True}
    assert initial_message("s")["is_initial"] is True
    assert user_message("q")["role"] == "user"
    built = assistant_message(result)
    assert built["charts"] == [b"x"] and built["has_code"] is True and built["is_initial"] is False
    assert error_message("boom")["content"] == ERROR_PREFIX + "boom"


def test_api_history_drops_summary_and_error_notices():
    messages = [initial_message("summary"), user_message("q1"),
                assistant_message({"content": "a1", "charts": [], "code_output": "", "code_error": None, "has_code": False}),
                error_message("rate limited")]
    assert api_history(messages) == [{"role": "user", "content": "q1"}, {"role": "assistant", "content": "a1"}]


def test_landing_copy_is_plain_ascii_and_complete():
    assert len(STEPS) == 3
    assert all(title and body for title, body in STEPS)
    assert all(text.isascii() for pair in STEPS for text in pair)
    assert all(point.isascii() for point in TRUST_POINTS)
