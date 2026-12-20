"""Kano response classification."""

from kano.models import Answer, Category

MATRIX: dict[tuple[Answer, Answer], Category] = {
    (Answer.LIKE, Answer.LIKE): Category.Q,
    (Answer.LIKE, Answer.EXPECT): Category.A,
    (Answer.LIKE, Answer.NEUTRAL): Category.A,
    (Answer.LIKE, Answer.TOLERATE): Category.A,
    (Answer.LIKE, Answer.DISLIKE): Category.O,
    (Answer.EXPECT, Answer.LIKE): Category.R,
    (Answer.EXPECT, Answer.EXPECT): Category.I,
    (Answer.EXPECT, Answer.NEUTRAL): Category.I,
    (Answer.EXPECT, Answer.TOLERATE): Category.I,
    (Answer.EXPECT, Answer.DISLIKE): Category.M,
    (Answer.NEUTRAL, Answer.LIKE): Category.R,
    (Answer.NEUTRAL, Answer.EXPECT): Category.I,
    (Answer.NEUTRAL, Answer.NEUTRAL): Category.I,
    (Answer.NEUTRAL, Answer.TOLERATE): Category.I,
    (Answer.NEUTRAL, Answer.DISLIKE): Category.M,
    (Answer.TOLERATE, Answer.LIKE): Category.R,
    (Answer.TOLERATE, Answer.EXPECT): Category.I,
    (Answer.TOLERATE, Answer.NEUTRAL): Category.I,
    (Answer.TOLERATE, Answer.TOLERATE): Category.I,
    (Answer.TOLERATE, Answer.DISLIKE): Category.M,
    (Answer.DISLIKE, Answer.LIKE): Category.R,
    (Answer.DISLIKE, Answer.EXPECT): Category.R,
    (Answer.DISLIKE, Answer.NEUTRAL): Category.R,
    (Answer.DISLIKE, Answer.TOLERATE): Category.R,
    (Answer.DISLIKE, Answer.DISLIKE): Category.Q,
}


def classify(functional: Answer, dysfunctional: Answer) -> Category:
    """Return the Kano category for a functional/dysfunctional answer pair.

    Raises:
        TypeError: If either argument is not an Answer.
    """
    if not isinstance(functional, Answer):
        raise TypeError(f"functional must be an Answer, got {functional!r}")
    if not isinstance(dysfunctional, Answer):
        raise TypeError(f"dysfunctional must be an Answer, got {dysfunctional!r}")

    return MATRIX[(functional, dysfunctional)]
