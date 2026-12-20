"""Tests for Kano feature analysis and ranking."""

import pytest

from kano.analysis import (
    analyze_survey,
    calculate_better_worse,
    dominant_category,
    rank_features,
    summarize_feature,
)
from kano.models import Answer, Category, FeatureAnswers, FeatureResult, Survey


def _result(name: str, categories: list[Category]) -> FeatureResult:
    """Create a feature result from its category observations."""
    return summarize_feature(name, categories)


@pytest.mark.parametrize(
    ("counts", "expected"),
    [
        ({Category.A: 4, Category.O: 1}, "A"),
        ({Category.A: 3, Category.O: 3}, "A/O"),
        ({Category.A: 2, Category.O: 2, Category.M: 2}, "A/O/M"),
        ({}, "N/A"),
        ({Category.R: 3, Category.Q: 1}, "R"),
        ({Category.R: 1, Category.Q: 4}, "Q"),
    ],
)
def test_dominant_category_handles_winners_and_ties(
    counts: dict[Category, int],
    expected: str,
) -> None:
    """Return all maximum categories in Kano order, including R and Q."""
    assert dominant_category(counts) == expected


def test_summarize_feature_calculates_known_survey_example() -> None:
    """Calculate the expected summary and coefficients for a 17-response example."""
    categories = (
        [Category.A] * 6
        + [Category.O] * 6
        + [Category.M]
        + [Category.I] * 4
    )

    result = summarize_feature("Browse items by category", categories)

    assert result.name == "Browse items by category"
    assert result.counts == {
        Category.A: 6,
        Category.O: 6,
        Category.M: 1,
        Category.I: 4,
        Category.R: 0,
        Category.Q: 0,
    }
    assert result.total == 17
    assert result.dominant == "A/O"
    assert result.better == pytest.approx(12 / 17)
    assert result.worse == pytest.approx(-7 / 17)


def test_calculate_better_worse_returns_zero_for_only_r_and_q() -> None:
    """Return zero coefficients when R and Q are the only responses."""
    assert calculate_better_worse({Category.R: 2, Category.Q: 3}) == (0.0, 0.0)


def test_analyze_survey_preserves_feature_order_and_classifies_pairs() -> None:
    """Analyze the survey's pairs without changing its feature ordering."""
    survey = Survey(
        respondent_count=1,
        features=[
            FeatureAnswers("Second", [(Answer.LIKE, Answer.DISLIKE)]),
            FeatureAnswers("First", [(Answer.LIKE, Answer.NEUTRAL)]),
        ],
        warnings=[],
    )

    results = analyze_survey(survey)

    assert [result.name for result in results] == ["Second", "First"]
    assert [result.dominant for result in results] == ["O", "A"]


def test_rank_features_orders_groups_then_scores_with_combined_dominants() -> None:
    """Prioritize M, O, A, and I groups and rank scores within each group."""
    results = [
        _result("Indifferent", [Category.I]),
        _result("A low", [Category.A, Category.A, Category.I]),
        _result("O low", [Category.O, Category.O, Category.A]),
        _result("Attractive", [Category.A]),
        _result("Must", [Category.M]),
        _result("O high", [Category.O]),
    ]

    ranked = rank_features(results)

    assert [result.name for result in ranked] == [
        "Must",
        "O high",
        "O low",
        "Attractive",
        "A low",
        "Indifferent",
    ]


def test_rank_features_places_combined_dominant_with_highest_priority_category() -> None:
    """Rank an A/O tie in O's group, ahead of the A group."""
    results = [
        _result("Attractive", [Category.A]),
        _result("Combined", [Category.A, Category.O]),
        _result("One-dimensional", [Category.O]),
    ]

    ranked = rank_features(results)

    assert [result.name for result in ranked] == [
        "One-dimensional",
        "Combined",
        "Attractive",
    ]


def test_rank_features_puts_r_and_q_last_with_deterministic_name_order() -> None:
    """Place R/Q at the end and resolve equal scores alphabetically."""
    results = [
        _result("Indifferent", [Category.I]),
        _result("Zulu Q", [Category.Q]),
        _result("Alpha R", [Category.R]),
        _result("Alpha Q", [Category.Q]),
        _result("Zulu R", [Category.R]),
    ]

    ranked = rank_features(results)

    assert [result.name for result in ranked] == [
        "Indifferent",
        "Alpha Q",
        "Alpha R",
        "Zulu Q",
        "Zulu R",
    ]
    assert ranked is not results
