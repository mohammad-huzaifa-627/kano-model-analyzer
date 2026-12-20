"""Tests for PNG chart generation."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pytest

from kano.analysis import summarize_feature
from kano.charts import plot_better_worse_scatter, plot_feature_bar, plot_stacked_bar
from kano.models import Category


def _assert_png(path: Path) -> None:
    """Check that the chart exists and contains a PNG image."""
    assert path.is_file()
    assert path.stat().st_size > 8
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_plot_stacked_bar(tmp_path: Path) -> None:
    """Save a stacked chart for multiple features and close the figure."""
    results = [
        summarize_feature("Search", [Category.A, Category.M]),
        summarize_feature("Alerts", [Category.O, Category.I]),
    ]
    path = tmp_path / "charts" / "stacked.png"
    figures = plt.get_fignums()
    assert plot_stacked_bar(results, path) == path
    _assert_png(path)
    assert plt.get_fignums() == figures
    assert matplotlib.get_backend().lower() == "agg"


def test_plot_better_worse_scatter(tmp_path: Path) -> None:
    """Save a scatter chart and close the figure."""
    path = tmp_path / "charts" / "scatter.png"
    figures = plt.get_fignums()
    assert plot_better_worse_scatter([summarize_feature("Search", [Category.O])], path) == path
    _assert_png(path)
    assert plt.get_fignums() == figures


def test_plot_feature_bar(tmp_path: Path) -> None:
    """Save a category-count chart and close the figure."""
    path = tmp_path / "charts" / "feature.png"
    figures = plt.get_fignums()
    assert plot_feature_bar(summarize_feature("Search", [Category.A, Category.Q]), path) == path
    _assert_png(path)
    assert plt.get_fignums() == figures


def test_plots_reject_empty_results(tmp_path: Path) -> None:
    """Report empty feature lists without producing charts."""
    path = tmp_path / "empty.png"
    with pytest.raises(ValueError, match="without feature results"):
        plot_stacked_bar([], path)
    with pytest.raises(ValueError, match="without feature results"):
        plot_better_worse_scatter([], path)
    assert not path.exists()


def test_plot_closes_figure_on_save_failure(tmp_path: Path) -> None:
    """Release the figure even when the requested output is unwritable."""
    figures = plt.get_fignums()
    path = tmp_path / "directory.png"
    path.mkdir()
    with pytest.raises(OSError):
        plot_feature_bar(summarize_feature("Search", [Category.M]), path)
    assert plt.get_fignums() == figures
