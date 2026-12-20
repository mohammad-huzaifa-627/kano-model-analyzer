"""Tests for exporting survey summaries and charts."""

import csv
from pathlib import Path

import pytest

from kano.analysis import summarize_feature
from kano.exporter import export_charts, export_results_csv
from kano.models import Category


def test_export_results_csv(tmp_path: Path) -> None:
    """Write the agreed CSV fields and round only the exported coefficients."""
    result = summarize_feature("Search, filters", [Category.A, Category.O, Category.I])
    path = tmp_path / "exports" / "results.csv"
    assert export_results_csv([result], path) == path
    assert path.is_file() and path.stat().st_size > 0
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    assert rows == [
        ["name", "A", "O", "M", "I", "R", "Q", "total", "dominant", "better", "worse"],
        ["Search, filters", "1", "1", "0", "1", "0", "0", "3", "A/O/I", "0.667", "-0.333"],
    ]
    assert result.better == pytest.approx(2 / 3)
    assert result.worse == pytest.approx(-1 / 3)


def test_export_charts(tmp_path: Path) -> None:
    """Write all chart types with unique Windows-safe filenames."""
    results = [
        summarize_feature(name, [Category.O]) for name in ['Search<>:"/\\|?*', "search", "CON"]
    ]
    output_dir = tmp_path / "nested" / "charts"
    paths = export_charts(results, output_dir)
    assert len(paths) == 2 + len(results)
    assert len({path.name.casefold() for path in paths}) == len(paths)
    for path in paths:
        assert path.parent == output_dir
        assert path.is_file() and path.stat().st_size > 0
        assert path.suffix == ".png"
        assert not any(character in path.name for character in '<>:"/\\|?*')
        assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_export_charts_rejects_empty_results(tmp_path: Path) -> None:
    """Give a clear error if no chart data is available."""
    with pytest.raises(ValueError, match="without feature results"):
        export_charts([], tmp_path / "charts")
