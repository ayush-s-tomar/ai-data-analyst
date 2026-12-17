import pandas as pd

from cleaning import (CleaningHistory, count_duplicates, drop_duplicate_rows, drop_missing_rows, fill_missing,
                      fill_options, trim_text)


def test_duplicates_are_counted_and_removed_without_touching_the_input():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    assert count_duplicates(df) == 1
    cleaned, removed = drop_duplicate_rows(df)
    assert removed == 1 and cleaned["a"].tolist() == [1, 2]
    assert len(df) == 3


def test_duplicates_with_unhashable_cells():
    df = pd.DataFrame({"x": [[1], [1], [2]]})
    assert count_duplicates(df) == 1
    assert len(drop_duplicate_rows(df)[0]) == 2


def test_drop_missing_rows():
    df = pd.DataFrame({"a": [1.0, None, 3.0]})
    cleaned, removed = drop_missing_rows(df, "a")
    assert removed == 1 and cleaned["a"].tolist() == [1.0, 3.0]


def test_fill_options_depend_on_the_column_type():
    assert fill_options(pd.Series([1.0, None])) == ["Median", "Mean", "Zero"]
    assert fill_options(pd.Series(["a", None])) == ["Most common", "Unknown"]


def test_fill_numeric_and_text_columns():
    df = pd.DataFrame({"n": [1.0, None, 3.0], "t": ["a", None, "a"]})
    assert fill_missing(df, "n", "Median")[0]["n"].tolist() == [1.0, 2.0, 3.0]
    assert fill_missing(df, "n", "Zero")[0]["n"].tolist() == [1.0, 0.0, 3.0]
    filled, count = fill_missing(df, "t", "Most common")
    assert filled["t"].tolist() == ["a", "a", "a"] and count == 1
    assert fill_missing(df, "t", "Unknown")[0]["t"].tolist() == ["a", "Unknown", "a"]
    assert df["n"].isna().sum() == 1


def test_fill_changes_nothing_when_there_is_nothing_to_fill_with():
    df = pd.DataFrame({"n": [None, None]}, dtype=float)
    assert fill_missing(df, "n", "Median")[1] == 0
    assert fill_missing(pd.DataFrame({"n": [1, 2]}), "n", "Median")[1] == 0


def test_trim_text_counts_changed_cells_only():
    df = pd.DataFrame({"t": [" a", "b ", "c", None], "n": [1, 2, 3, 4]})
    cleaned, changed = trim_text(df)
    assert changed == 2 and cleaned["t"].tolist()[:3] == ["a", "b", "c"]
    assert df["t"].iloc[0] == " a"


def test_history_keeps_the_original_and_a_limited_undo_stack():
    history = CleaningHistory(limit=3)
    frames = [pd.DataFrame({"v": [i]}) for i in range(5)]
    for i, frame in enumerate(frames):
        history.push(f"step {i}", frame)
    assert len(history) == 3 and history.original is frames[0]
    assert history.last_description == "step 4"
    description, before = history.undo()
    assert description == "step 4" and before is frames[4]
    history.clear()
    assert history.original is None and not history.can_undo and history.undo() is None
