"""Feature analysis and ranking."""

from kano.classifier import classify
from kano.models import Category, FeatureAnswers, FeatureResult, Survey

_RANKED_GROUPS: tuple[tuple[Category, ...], ...] = (
    (Category.M,),
    (Category.O,),
    (Category.A,),
    (Category.I,),
    (Category.R, Category.Q),
)
_CATEGORY_PRIORITIES = {
    category: priority
    for priority, categories in enumerate(_RANKED_GROUPS)
    for category in categories
}


def _validate_counts(counts: dict[Category, int]) -> None:
    """Validate that counts contain only categories and non-negative integers.

    Raises:
        TypeError: If counts, a key, or a value has an unsupported type.
        ValueError: If a category count is negative.
    """
    if not isinstance(counts, dict):
        raise TypeError(f"counts must be a dict, got {type(counts).__name__}")

    for category, count in counts.items():
        if not isinstance(category, Category):
            raise TypeError(f"count key must be a Category, got {category!r}")
        if not isinstance(count, int) or isinstance(count, bool):
            raise TypeError(f"count for {category.value} must be an integer, got {count!r}")
        if count < 0:
            raise ValueError(f"count for {category.value} cannot be negative, got {count}")


def _priority_for_dominant(dominant: str) -> int:
    """Return the ranking-group priority for a single or combined dominant value.

    Raises:
        TypeError: If the dominant value is not a string.
        ValueError: If it does not contain valid category letters or ``N/A``.
    """
    if not isinstance(dominant, str):
        raise TypeError(f"dominant must be a string, got {type(dominant).__name__}")
    if dominant == "N/A":
        return len(_RANKED_GROUPS)

    category_values = {category.value: category for category in Category}
    tokens = dominant.split("/")
    if not tokens or any(token not in category_values for token in tokens):
        raise ValueError(f"invalid dominant category: {dominant!r}")

    return min(_CATEGORY_PRIORITIES[category_values[token]] for token in tokens)


def dominant_category(counts: dict[Category, int]) -> str:
    """Return all maximum-count categories in Kano order, or ``N/A`` when all are zero.

    Raises:
        TypeError: If counts or its keys or values have unsupported types.
        ValueError: If any category count is negative.
    """
    _validate_counts(counts)
    maximum = max((counts.get(category, 0) for category in Category), default=0)
    if maximum == 0:
        return "N/A"

    return "/".join(
        category.value
        for category in Category
        if counts.get(category, 0) == maximum
    )


def calculate_better_worse(counts: dict[Category, int]) -> tuple[float, float]:
    """Calculate Better and Worse coefficients, excluding R and Q from the denominator.

    Raises:
        TypeError: If counts or its keys or values have unsupported types.
        ValueError: If any category count is negative.
    """
    _validate_counts(counts)
    attractive = counts.get(Category.A, 0)
    one_dimensional = counts.get(Category.O, 0)
    must_be = counts.get(Category.M, 0)
    indifferent = counts.get(Category.I, 0)
    denominator = attractive + one_dimensional + must_be + indifferent
    if denominator == 0:
        return 0.0, 0.0

    better = (attractive + one_dimensional) / denominator
    worse = -(one_dimensional + must_be) / denominator
    return better, worse


def summarize_feature(name: str, categories: list[Category]) -> FeatureResult:
    """Count category observations and calculate a feature's summary statistics.

    Raises:
        TypeError: If the name, categories collection, or a category has an unsupported type.
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a string, got {type(name).__name__}")
    if not isinstance(categories, list):
        raise TypeError(f"categories must be a list, got {type(categories).__name__}")

    counts = dict.fromkeys(Category, 0)
    for category in categories:
        if not isinstance(category, Category):
            raise TypeError(f"each category must be a Category, got {category!r}")
        counts[category] += 1

    better, worse = calculate_better_worse(counts)
    return FeatureResult(
        name=name,
        counts=counts,
        total=len(categories),
        dominant=dominant_category(counts),
        better=better,
        worse=worse,
    )


def analyze_survey(survey: Survey) -> list[FeatureResult]:
    """Classify every response pair in each survey feature and summarize in feature order.

    Raises:
        TypeError: If the survey, a feature, or an answer pair has an unsupported type or shape.
    """
    if not isinstance(survey, Survey):
        raise TypeError(f"survey must be a Survey, got {type(survey).__name__}")

    results = []
    for feature in survey.features:
        if not isinstance(feature, FeatureAnswers):
            raise TypeError(f"survey features must be FeatureAnswers, got {feature!r}")

        categories = []
        for pair in feature.pairs:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise TypeError(f"answer pair must be a two-item tuple, got {pair!r}")
            categories.append(classify(pair[0], pair[1]))
        results.append(summarize_feature(feature.name, categories))
    return results


def rank_features(results: list[FeatureResult]) -> list[FeatureResult]:
    """Return a new feature list ordered by Kano priority, score, and name.

    Raises:
        TypeError: If results is not a list of FeatureResult instances.
        ValueError: If a result has an invalid dominant category value.
    """
    if not isinstance(results, list):
        raise TypeError(f"results must be a list, got {type(results).__name__}")
    if any(not isinstance(result, FeatureResult) for result in results):
        raise TypeError("results must contain only FeatureResult instances")

    return sorted(
        results,
        key=lambda result: (
            _priority_for_dominant(result.dominant),
            -(result.better + abs(result.worse)),
            result.name.casefold(),
            result.name,
        ),
    )
