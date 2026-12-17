from provenance import columns_used

COLUMNS = ["region", "revenue", "units", "date", "d"]


def test_string_and_attribute_references_are_found_in_order():
    code = "print(df.groupby('region')['revenue'].sum())\nprint(df.units.mean())"
    assert columns_used(code, COLUMNS) == ["region", "revenue", "units"]


def test_method_names_are_not_mistaken_for_columns():
    assert columns_used("x = df['d'].dt.date", COLUMNS) == ["d"]


def test_unknown_names_syntax_errors_and_empty_code_are_safe():
    assert columns_used("print(df['nope'])", COLUMNS) == []
    assert columns_used("print(", COLUMNS) == []
    assert columns_used("", COLUMNS) == []
    assert columns_used(None, COLUMNS) == []


def test_non_text_column_names_are_compared_as_text():
    assert columns_used("print(df['2024'].sum())", [2024, 2025]) == ["2024"]
