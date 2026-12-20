"""Export Kano survey summaries and charts to files."""

import csv
import re
from pathlib import Path

from kano.charts import plot_better_worse_scatter, plot_feature_bar, plot_stacked_bar
from kano.models import Category, FeatureResult


def export_results_csv(results: list[FeatureResult], output_path: Path) -> Path:
    """Export feature summaries to a CSV file and return its output path.

    Raises:
        OSError: If the CSV cannot be written to the output path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "name",
                *[category.value for category in Category],
                "total",
                "dominant",
                "better",
                "worse",
            ]
        )
        for result in results:
            writer.writerow(
                [
                    result.name,
                    *[result.counts.get(category, 0) for category in Category],
                    result.total,
                    result.dominant,
                    round(result.better, 3),
                    round(result.worse, 3),
                ]
            )
    return output_path


def _safe_filename(name: str) -> str:
    """Remove illegal Windows filename characters and trailing spaces or dots."""
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name).strip(" .") or "feature"


def export_charts(results: list[FeatureResult], output_dir: Path) -> list[Path]:
    """Export the supported charts to a directory and return their paths.

    Raises:
        ValueError: If there are no results to export.
        OSError: If a chart cannot be written to the output directory.
    """
    if not results:
        raise ValueError("Cannot export charts without feature results")
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [
        plot_stacked_bar(results, output_dir / "stacked_bar.png"),
        plot_better_worse_scatter(results, output_dir / "better_worse_scatter.png"),
    ]
    used_names = {path.name.casefold() for path in paths}
    for result in results:
        name = f"feature_{_safe_filename(result.name)}"
        filename = f"{name}.png"
        suffix = 2
        while filename.casefold() in used_names:
            filename = f"{name}_{suffix}.png"
            suffix += 1
        used_names.add(filename.casefold())
        paths.append(plot_feature_bar(result, output_dir / filename))
    return paths
