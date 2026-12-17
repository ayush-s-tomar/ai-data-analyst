from ui_helpers import split_answer

CONTENT = ("**Analysis:** Sum revenue per region.\n\n"
           "```python\nprint(df.groupby('region')['revenue'].sum())\n```\n\n"
           "**Interpretation:**\nWest leads with 309,500 in revenue.")


def test_answer_is_split_into_approach_code_and_summary():
    parts = split_answer(CONTENT)
    assert parts["analysis"] == "Sum revenue per region."
    assert parts["code"] == "print(df.groupby('region')['revenue'].sum())"
    assert parts["summary"] == "West leads with 309,500 in revenue."


def test_plain_text_becomes_the_summary():
    parts = split_answer("I can't answer that from this dataset: no salary column.")
    assert parts["summary"].startswith("I can't answer")
    assert parts["code"] == "" and parts["analysis"] == ""


def test_missing_interpretation_falls_back_to_text_without_code():
    parts = split_answer("**Analysis:** x\n\n```python\nprint(1)\n```\n\nDone.")
    assert "print(1)" not in parts["summary"] and "Done." in parts["summary"]


def test_empty_content_is_safe():
    assert split_answer("")["summary"] == ""
    assert split_answer(None)["code"] == ""
