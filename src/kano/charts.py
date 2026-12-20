"""Generate Kano survey charts as PNG files."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from kano.models import Category, FeatureResult  # noqa: E402

_CATEGORY_COLORS = ("#2a9d8f", "#457b9d", "#e9c46a", "#8d99ae", "#e76f51", "#8064a2")


def _save_chart(figure: Figure, output_path: Path) -> Path:
    """Create parent folders, write a PNG, and return its path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(output_path, format="png", dpi=150)
    return output_path


def plot_stacked_bar(results: list[FeatureResult], output_path: Path) -> Path:
    """Create a stacked bar chart of category counts and return its output path.

    Raises:
        ValueError: If there are no results to plot.
        OSError: If the chart cannot be written to the output path.
    """
    if not results:
        raise ValueError("Cannot plot a stacked bar chart without feature results")

    figure, axis = plt.subplots(figsize=(max(7, len(results) * 0.8), 5))
    try:
        positions = range(len(results))
        bottom = [0] * len(results)
        for category, color in zip(Category, _CATEGORY_COLORS):
            counts = [result.counts.get(category, 0) for result in results]
            axis.bar(positions, counts, bottom=bottom, label=category.value, color=color)
            bottom = [previous + count for previous, count in zip(bottom, counts)]
        axis.set_xticks(
            list(positions), [result.name for result in results], rotation=30, ha="right"
        )
        axis.set_ylabel("Respondents")
        axis.set_title("Kano category counts by feature")
        axis.legend(title="Category")
        return _save_chart(figure, output_path)
    finally:
        plt.close(figure)


def plot_better_worse_scatter(results: list[FeatureResult], output_path: Path) -> Path:
    """Create a Better-Worse scatter chart and return its output path.

    Raises:
        ValueError: If there are no results to plot.
        OSError: If the chart cannot be written to the output path.
    """
    if not results:
        raise ValueError("Cannot plot a scatter chart without feature results")

    figure, axis = plt.subplots(figsize=(7, 6))
    try:
        x = [abs(result.worse) for result in results]
        y = [result.better for result in results]
        axis.scatter(x, y, color="#457b9d", zorder=3)
        for result, worse, better in zip(results, x, y):
            offset = (-5 if worse > 0.5 else 5, -5 if better > 0.5 else 5)
            axis.annotate(
                result.name,
                (worse, better),
                xytext=offset,
                textcoords="offset points",
                ha="right" if worse > 0.5 else "left",
                va="top" if better > 0.5 else "bottom",
            )
        axis.axvline(0.5, color="gray", linestyle="--")
        axis.axhline(0.5, color="gray", linestyle="--")
        axis.set(xlim=(0, 1), ylim=(0, 1), xlabel="Worse (absolute)", ylabel="Better")
        axis.set_title("Better-Worse coefficients")
        return _save_chart(figure, output_path)
    finally:
        plt.close(figure)


def plot_feature_bar(result: FeatureResult, output_path: Path) -> Path:
    """Create a category-count bar chart for one feature and return its output path.

    Raises:
        OSError: If the chart cannot be written to the output path.
    """
    figure, axis = plt.subplots(figsize=(7, 5))
    try:
        axis.bar(
            [category.value for category in Category],
            [result.counts.get(category, 0) for category in Category],
            color=_CATEGORY_COLORS,
        )
        axis.set(xlabel="Category", ylabel="Respondents", title=result.name)
        return _save_chart(figure, output_path)
    finally:
        plt.close(figure)
