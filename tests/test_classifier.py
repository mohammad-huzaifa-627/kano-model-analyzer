"""Tests for Kano response classification."""

import pytest

from kano.classifier import classify
from kano.models import Answer, Category


@pytest.mark.parametrize(
    ("functional", "dysfunctional", "expected"),
    [
        (Answer.LIKE, Answer.LIKE, Category.Q),
        (Answer.LIKE, Answer.EXPECT, Category.A),
        (Answer.LIKE, Answer.NEUTRAL, Category.A),
        (Answer.LIKE, Answer.TOLERATE, Category.A),
        (Answer.LIKE, Answer.DISLIKE, Category.O),
        (Answer.EXPECT, Answer.LIKE, Category.R),
        (Answer.EXPECT, Answer.EXPECT, Category.I),
        (Answer.EXPECT, Answer.NEUTRAL, Category.I),
        (Answer.EXPECT, Answer.TOLERATE, Category.I),
        (Answer.EXPECT, Answer.DISLIKE, Category.M),
        (Answer.NEUTRAL, Answer.LIKE, Category.R),
        (Answer.NEUTRAL, Answer.EXPECT, Category.I),
        (Answer.NEUTRAL, Answer.NEUTRAL, Category.I),
        (Answer.NEUTRAL, Answer.TOLERATE, Category.I),
        (Answer.NEUTRAL, Answer.DISLIKE, Category.M),
        (Answer.TOLERATE, Answer.LIKE, Category.R),
        (Answer.TOLERATE, Answer.EXPECT, Category.I),
        (Answer.TOLERATE, Answer.NEUTRAL, Category.I),
        (Answer.TOLERATE, Answer.TOLERATE, Category.I),
        (Answer.TOLERATE, Answer.DISLIKE, Category.M),
        (Answer.DISLIKE, Answer.LIKE, Category.R),
        (Answer.DISLIKE, Answer.EXPECT, Category.R),
        (Answer.DISLIKE, Answer.NEUTRAL, Category.R),
        (Answer.DISLIKE, Answer.TOLERATE, Category.R),
        (Answer.DISLIKE, Answer.DISLIKE, Category.Q),
    ],
)
def test_classify_returns_expected_category(
    functional: Answer,
    dysfunctional: Answer,
    expected: Category,
) -> None:
    """Classify every functional/dysfunctional pair according to the matrix."""
    assert classify(functional, dysfunctional) is expected


def test_classify_rejects_non_answer_values() -> None:
    """Reject arguments that are not Answer enum values."""
    with pytest.raises(TypeError, match="functional must be an Answer"):
        classify("Like", Answer.DISLIKE)  # type: ignore[arg-type]

    with pytest.raises(TypeError, match="dysfunctional must be an Answer"):
        classify(Answer.LIKE, "Dislike")  # type: ignore[arg-type]
