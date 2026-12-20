"""Text report formatting for Kano feature summaries."""

from tabulate import tabulate

from kano.models import Category, FeatureResult

_MAX_FEATURE_LENGTH = 50
_HEADERS = [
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


def format_summary_table(results: list[FeatureResult]) -> str:
    """Format feature summaries as a readable table in the supplied ranking order.

    Raises:
        TypeError: If the results contain values that are not FeatureResult objects.
    """
    rows = []
    for rank, result in enumerate(results, start=1):
        if not isinstance(result, FeatureResult):
            raise TypeError("results must contain only FeatureResult objects")
        name = result.name
        if len(name) > _MAX_FEATURE_LENGTH:
            name = name[: _MAX_FEATURE_LENGTH - 3] + "..."
        rows.append(
            [
                rank,
                name,
                *[result.counts.get(category, 0) for category in Category],
                result.total,
                result.dominant,
                result.better,
                result.worse,
            ]
        )
    return tabulate(
        rows, headers=_HEADERS, floatfmt=".3f", disable_numparse=[1, 9] if rows else False
    )
