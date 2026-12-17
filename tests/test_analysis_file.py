import json

import pytest

from analysis_file import MAX_QUESTIONS, build_analysis, compatibility, dumps, loads
from ui_helpers import assistant_message, error_message, initial_message, user_message

ANSWER = {"content": "ok", "charts": [], "code_output": "", "code_error": None, "has_code": False}


def conversation():
    return [initial_message("summary"), user_message("Total revenue?"), assistant_message(ANSWER),
            user_message("Average units?"), error_message("boom"),
            user_message("Total revenue?"), assistant_message(ANSWER)]


def test_only_answered_questions_are_saved_in_order_without_data():
    analysis = build_analysis("sales.csv", ["region", "revenue"], conversation(), "1.3.0")
    assert analysis["questions"] == ["Total revenue?"]
    assert analysis["dataset"] == {"filename": "sales.csv", "columns": ["region", "revenue"]}
    assert "Average units?" not in analysis["questions"]
    assert "summary" not in dumps(analysis)


def test_an_analysis_survives_a_round_trip():
    analysis = build_analysis("sales.csv", ["region"], conversation(), "1.3.0")
    assert loads(dumps(analysis)) == analysis


def test_questions_are_capped():
    messages = [initial_message("s")]
    for i in range(MAX_QUESTIONS + 10):
        messages += [user_message(f"question {i}"), assistant_message(ANSWER)]
    assert len(build_analysis("f.csv", [], messages, "1")["questions"]) == MAX_QUESTIONS


@pytest.mark.parametrize("text", [
    "not json",
    "[1, 2]",
    json.dumps({"format": 2, "questions": ["q"]}),
    json.dumps({"format": 1, "questions": []}),
    json.dumps({"format": 1, "questions": [1, 2]}),
    json.dumps({"format": 1, "questions": ["q"] * 31}),
    json.dumps({"format": 1, "questions": ["q"], "dataset": {"columns": "region"}}),
    "x" * 200_001,
])
def test_invalid_files_are_rejected_with_a_readable_reason(text):
    with pytest.raises(ValueError):
        loads(text)


def test_loaded_questions_are_cleaned():
    text = json.dumps({"format": 1, "questions": ["  total \n revenue?  "], "dataset": {"filename": "f.csv", "columns": []}})
    assert loads(text)["questions"] == ["total revenue?"]


def test_compatibility_lists_missing_columns():
    analysis = {"dataset": {"columns": ["region", "bonus"]}}
    assert compatibility(analysis, ["region", "revenue"]) == {"missing": ["bonus"]}
