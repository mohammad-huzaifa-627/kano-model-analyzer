"""Kano response classification interface."""

from kano.models import Answer, Category


def classify(functional: Answer, dysfunctional: Answer) -> Category:
    """Classify a functional and dysfunctional answer pair using the Kano matrix.

    Raises:
        TypeError: If either argument is not an Answer.
        NotImplementedError: Until classification is implemented.
    """
    raise NotImplementedError
