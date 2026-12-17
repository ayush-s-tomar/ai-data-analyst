import pandas as pd

from explore import filter_frame

DF = pd.DataFrame({"region": ["North", "West", None], "revenue": [10, 20, 30], "note": ["a", "wes", "b"]})


def test_search_is_case_insensitive_across_shown_columns():
    view = filter_frame(DF, ["region", "revenue"], "wES")
    assert view["region"].tolist() == ["West"]


def test_search_only_looks_at_the_shown_columns():
    view = filter_frame(DF, ["region"], "wes")
    assert len(view) == 1
    assert list(view.columns) == ["region"]
    assert len(filter_frame(DF, ["revenue"], "wes")) == 0


def test_missing_values_do_not_match_text_like_nan():
    assert len(filter_frame(DF, ["region"], "na")) == 0


def test_empty_query_and_unknown_columns():
    assert len(filter_frame(DF, ["region", "nope"], "")) == 3
    assert list(filter_frame(DF, ["region", "nope"], "").columns) == ["region"]
    assert len(filter_frame(DF, [], "x")) == 3
