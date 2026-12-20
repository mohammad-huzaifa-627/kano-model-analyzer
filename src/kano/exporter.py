"""Result export interfaces."""

from pathlib import Path

from kano.models import FeatureResult


def export_results_csv(results: list[FeatureResult], output_path: Path) -> Path:
    """Export feature summaries to a CSV file and return its output path.

    Raises:
        OSError: If the CSV cannot be written to the output path.
        NotImplementedError: Until CSV export is implemented.
    """
    raise NotImplementedError


def export_charts(results: list[FeatureResult], output_dir: Path) -> list[Path]:
    """Export the supported charts to a directory and return their paths.

    Raises:
        OSError: If a chart cannot be written to the output directory.
        NotImplementedError: Until chart export is implemented.
    """
    raise NotImplementedError
