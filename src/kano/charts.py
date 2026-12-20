"""Chart generation interfaces."""

from pathlib import Path

from kano.models import FeatureResult


def plot_stacked_bar(results: list[FeatureResult], output_path: Path) -> Path:
    """Create a stacked bar chart of category counts and return its output path.

    Raises:
        OSError: If the chart cannot be written to the output path.
        NotImplementedError: Until chart generation is implemented.
    """
    raise NotImplementedError


def plot_better_worse_scatter(results: list[FeatureResult], output_path: Path) -> Path:
    """Create a Better-Worse scatter chart and return its output path.

    Raises:
        OSError: If the chart cannot be written to the output path.
        NotImplementedError: Until chart generation is implemented.
    """
    raise NotImplementedError


def plot_feature_bar(result: FeatureResult, output_path: Path) -> Path:
    """Create a category-count bar chart for one feature and return its output path.

    Raises:
        OSError: If the chart cannot be written to the output path.
        NotImplementedError: Until chart generation is implemented.
    """
    raise NotImplementedError
