"""Tests for the terminal summary table."""

import pytest

from kano.models import Category, FeatureResult
from kano.report import format_summary_table


def _result(name: str) -> FeatureResult:
    """Create an independent feature summary with fractional coefficients."""
    return FeatureResult(name, {Category.A: 1, Category.M: 2}, 3, "M", 1 / 3, -2 / 3)


def test_format_summary_table_displays_columns_and_rank() -> None:
    """Show all requested columns, zero counts, and three decimal places."""
    results = [_result("Search"), _result("0002")]
    table = format_summary_table(results)
    lines = table.splitlines()
    assert lines[0].split() == [
        "Rank",
        "Feature",
        "A",
        "O",
        "M",
        "I",
        "R",
        "Q",
        "Total",
        "Dominant",
        "Better",
        "Worse",
    ]
    assert lines[2].split() == [
        "1",
        "Search",
        "1",
        "0",
        "2",
        "0",
        "0",
        "0",
        "3",
        "M",
        "0.333",
        "-0.667",
    ]
    assert lines[3].split()[:2] == ["2", "0002"]
    assert results[0].better == 1 / 3
    assert results[0].worse == -2 / 3


def test_format_summary_table_truncates_only_long_feature_names() -> None:
    """Keep names of 50 characters and limit longer names to 50 including ellipsis."""
    exact = "a" * 50
    long = "b" * 51
    table = format_summary_table([_result(exact), _result(long)])
    assert exact in table
    assert "b" * 47 + "..." in table
    assert long not in table


def test_format_summary_table_has_fixed_decimal_places() -> None:
    """Format whole-number coefficients with trailing zeros."""
    result = FeatureResult("Search", {Category.A: 1}, 1, "A", 1.0, 0.0)
    table = format_summary_table([result])
    assert "1.000" in table
    assert "0.000" in table


def test_format_summary_table_empty_results() -> None:
    """Return a header-only report for an empty result list."""
    assert format_summary_table([]).splitlines()[0].split()[0] == "Rank"


def test_format_summary_table_rejects_invalid_result() -> None:
    """Reject an object outside the shared result contract."""
    with pytest.raises(TypeError, match="FeatureResult"):
        format_summary_table([None])  # type: ignore[list-item]
