from verify import check_figures


def test_matching_figures_pass():
    assert check_figures("Total revenue is 1,229,000.", "1229000\n") == {"checked": True, "total": 1, "unverified": []}


def test_rounding_suffixes_and_percentages_are_understood():
    assert check_figures("Revenue is about $1.2M.", "1229000")["unverified"] == []
    assert check_figures("West is 25.2% of revenue.", "0.2518")["unverified"] == []
    assert check_figures("Average salary is 86,135.", "86135.3167")["unverified"] == []
    assert check_figures("It is 1,229,000.", "1.229e+06")["unverified"] == []


def test_a_wrong_figure_is_flagged():
    result = check_figures("Total revenue is 61,234.", "60")
    assert result["unverified"] == ["61,234"] and result["total"] == 1


def test_a_truncated_figure_is_flagged_but_a_rounded_one_is_not():
    assert check_figures("The mean is 9.5.", "9.57")["unverified"] == ["9.5"]
    assert check_figures("The mean is 9.6.", "9.57")["unverified"] == []


def test_signs_are_ignored_when_matching():
    assert check_figures("The correlation is -0.04.", "-0.0428")["unverified"] == []


def test_trivial_numbers_are_ignored():
    result = check_figures("The top 3 regions in 2024 are listed.", "West North South")
    assert result == {"checked": False, "total": 0, "unverified": []}
    assert check_figures("1. West leads\n2. North follows", "x")["checked"] is False


def test_numbers_from_the_question_code_and_dataset_are_allowed():
    assert check_figures("Showing the top 25 rows.", "foo", question="top 25")["unverified"] == []
    assert check_figures("It uses head(40).", "foo", code="df.head(40)")["unverified"] == []
    assert check_figures("There are 120 rows and 6 columns.", "foo", facts=(120, 6))["unverified"] == []


def test_nothing_is_checked_without_printed_output():
    assert check_figures("Revenue is 5,000.", "")["checked"] is False
    assert check_figures("Revenue is 5,000.", "   \n")["checked"] is False


def test_a_repeated_figure_counts_once():
    assert check_figures("It is 60 and again 60.", "60")["total"] == 1


def test_identifiers_with_digits_are_not_figures():
    assert check_figures("Column q3_total and v2 and float64 are used.", "x")["checked"] is False
