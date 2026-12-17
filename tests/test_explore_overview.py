import pandas as pd

from explore import correlation_matrix, describe_correlation, missing_by_column, top_correlations


def test_missing_by_column_ranks_worst_first_and_skips_complete_columns():
    df = pd.DataFrame({"a": [1, None, None], "b": [1, 2, 3], "c": [None, "x", "y"]})
    table = missing_by_column(df)
    assert table["Column"].tolist() == ["a", "c"]
    assert table["Missing"].tolist() == [2, 1]
    assert table["Percent"].tolist() == [66.7, 33.3]


def test_no_missing_values_gives_an_empty_table():
    assert missing_by_column(pd.DataFrame({"a": [1, 2]})).empty


def test_correlation_matrix_uses_varying_numeric_columns_only():
    df = pd.DataFrame({"x": [1, 2, 3, 4], "y": [2, 4, 6, 8], "z": [4, 3, 2, 1],
                       "const": [1, 1, 1, 1], "t": list("abcd")})
    corr = correlation_matrix(df)
    assert list(corr.columns) == ["x", "y", "z"]
    assert corr.loc["x", "y"] == 1.0 and corr.loc["x", "z"] == -1.0


def test_correlation_matrix_needs_two_numeric_columns():
    assert correlation_matrix(pd.DataFrame({"x": [1, 2, 3], "t": list("abc")})).empty


def test_top_correlations_are_readable_and_strongest_first():
    df = pd.DataFrame({"x": [1, 2, 3, 4], "y": [2, 4, 6, 8], "w": [1, 3, 2, 4]})
    lines = top_correlations(correlation_matrix(df))
    assert lines[0].startswith("x and y: +1.00") and "very strong positive" in lines[0]
    assert len(lines) == 3


def test_describe_correlation_bands():
    assert describe_correlation(0.1) == "very weak positive"
    assert describe_correlation(-0.5) == "moderate negative"
    assert describe_correlation(0.9) == "very strong positive"
    assert describe_correlation(0.0) == "very weak"
