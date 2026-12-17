import pandas as pd

from explore import column_stats, format_number, numeric_histogram, stats_table, top_values


def test_format_number():
    assert format_number(1234567.89) == "1,234,568"
    assert format_number(3.14159) == "3.142"
    assert format_number(0.5) == "0.5"


def test_histogram_keeps_numeric_order_and_counts_every_value():
    frame = numeric_histogram(pd.Series(range(1, 11)), bins=5)
    assert frame["Rows"].sum() == 10 and len(frame) == 5
    assert frame.index.is_monotonic_increasing and frame.index.name == "value"


def test_histogram_handles_constant_and_empty_columns():
    assert numeric_histogram(pd.Series([5, 5, 5]))["Rows"].sum() == 3
    assert len(numeric_histogram(pd.Series([None, None], dtype=float))) == 0


def test_top_values_counts_shares_and_missing():
    table = top_values(pd.Series(["a", "a", "b", None]))
    assert table.loc[0, "Value"] == "a" and table.loc[0, "Rows"] == 2 and table.loc[0, "Share"] == 50.0
    assert "(missing)" in table["Value"].tolist()


def test_column_stats_for_numbers_and_text():
    numbers = column_stats(pd.Series([1, 2, 3]))
    assert numbers["type"] == "number" and numbers["mean"] == 2.0 and numbers["headline"] == ("Mean", "2")
    assert "Mean" in stats_table(numbers)["Statistic"].tolist()
    text = column_stats(pd.Series(["x", "y", "y"]))
    assert text["headline"] == ("Most common", "y") and text["unique"] == 2
    assert stats_table(text).empty


def test_column_stats_for_dates_and_empty_numbers():
    dates = column_stats(pd.Series(pd.to_datetime(["2024-01-01", "2024-03-05"])))
    assert dates["type"] == "date" and dates["headline"] == ("Latest", "2024-03-05")
    assert column_stats(pd.Series([None, None], dtype=float))["headline"] == ("Most common", "n/a")
