"""Feature analysis and ranking interfaces."""

from kano.models import Category, FeatureResult, Survey


def dominant_category(counts: dict[Category, int]) -> str:
    """Return the most frequent category, combining tied categories with slashes.

    Raises:
        ValueError: If category counts are invalid.
        NotImplementedError: Until category selection is implemented.
    """
    raise NotImplementedError


def calculate_better_worse(counts: dict[Category, int]) -> tuple[float, float]:
    """Calculate the Better and Worse satisfaction coefficients from category counts.

    Raises:
        ValueError: If category counts are invalid.
        NotImplementedError: Until coefficient calculation is implemented.
    """
    raise NotImplementedError


def summarize_feature(name: str, categories: list[Category]) -> FeatureResult:
    """Summarize category observations for one feature.

    Raises:
        ValueError: If the feature name or category observations are invalid.
        NotImplementedError: Until feature summarization is implemented.
    """
    raise NotImplementedError


def analyze_survey(survey: Survey) -> list[FeatureResult]:
    """Analyze every feature in a survey and return its summaries.

    Raises:
        TypeError: If the provided survey is not a Survey.
        NotImplementedError: Until survey analysis is implemented.
    """
    raise NotImplementedError


def rank_features(results: list[FeatureResult]) -> list[FeatureResult]:
    """Return feature results ordered by the Kano prioritization rules.

    Raises:
        TypeError: If the results contain values that are not FeatureResult objects.
        NotImplementedError: Until feature ranking is implemented.
    """
    raise NotImplementedError
