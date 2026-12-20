"""Tests for the CLI using mocked survey and analysis modules."""

from pathlib import Path
from unittest.mock import Mock, call

import pytest
import uvicorn

from kano import cli
from kano.exceptions import MalformedSurveyError
from kano.models import Category, FeatureResult, Survey


@pytest.fixture
def pipeline(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Mock the CLI's external pipeline dependencies and capture call order."""
    operations = Mock()
    operations.load.return_value = Survey(2, [], ["Skipped one missing response"])
    operations.analyze.return_value = [FeatureResult("Search", {Category.A: 2}, 2, "A", 1, 0)]
    operations.rank.return_value = list(operations.analyze.return_value)
    operations.report.return_value = "Ranked survey results"
    monkeypatch.setattr(cli.loader, "load_survey", operations.load)
    monkeypatch.setattr(cli.analysis, "analyze_survey", operations.analyze)
    monkeypatch.setattr(cli.analysis, "rank_features", operations.rank)
    monkeypatch.setattr(cli.report, "format_summary_table", operations.report)
    monkeypatch.setattr(cli.exporter, "export_results_csv", operations.csv)
    monkeypatch.setattr(cli.exporter, "export_charts", operations.charts)
    return operations


def test_analyze_success(pipeline: Mock, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Pass ranked results through every pipeline operation and display warnings."""
    input_path = tmp_path / "survey.csv"
    output_dir = tmp_path / "exports"
    assert cli.main(["analyze", str(input_path), "--out-dir", str(output_dir)]) == 0
    assert output_dir.is_dir()
    assert pipeline.mock_calls == [
        call.load(input_path),
        call.analyze(pipeline.load.return_value),
        call.rank(pipeline.analyze.return_value),
        call.report(pipeline.rank.return_value),
        call.csv(pipeline.rank.return_value, output_dir / "results.csv"),
        call.charts(pipeline.rank.return_value, output_dir),
    ]
    captured = capsys.readouterr()
    assert "Ranked survey results" in captured.out
    assert "Warning: Skipped one missing response" in captured.err


def test_analyze_no_charts(
    pipeline: Mock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Use the default directory and export only a CSV when requested."""
    monkeypatch.chdir(tmp_path)
    assert cli.main(["analyze", "survey.csv", "--no-charts"]) == 0
    pipeline.csv.assert_called_once_with(
        pipeline.rank.return_value, Path("kano_results/results.csv")
    )
    pipeline.charts.assert_not_called()
    assert (tmp_path / "kano_results").is_dir()


def test_analyze_malformed_survey(pipeline: Mock, capsys: pytest.CaptureFixture) -> None:
    """Return failure with a readable error and skip downstream operations."""
    pipeline.load.side_effect = MalformedSurveyError("Missing dysfunctional partner")
    assert cli.main(["analyze", "broken.csv"]) == 1
    error = capsys.readouterr().err
    assert "Missing dysfunctional partner" in error
    assert "Traceback" not in error
    pipeline.analyze.assert_not_called()
    pipeline.csv.assert_not_called()
    pipeline.charts.assert_not_called()


@pytest.mark.parametrize("debug_args", [[], ["--debug"]])
def test_analyze_unexpected_error(
    pipeline: Mock,
    capsys: pytest.CaptureFixture,
    debug_args: list[str],
) -> None:
    """Show unexpected failures with tracebacks only in debug mode."""
    pipeline.load.side_effect = RuntimeError("Unexpected failure")
    assert cli.main(["analyze", "survey.csv", *debug_args]) == 1
    error = capsys.readouterr().err
    assert "Unexpected failure" in error
    assert ("Traceback" in error) is bool(debug_args)


def test_debug_flag_before_subcommand(pipeline: Mock, capsys: pytest.CaptureFixture) -> None:
    """Preserve debug mode when entered as a global option."""
    pipeline.load.side_effect = RuntimeError("Unexpected failure")
    assert cli.main(["--debug", "analyze", "survey.csv"]) == 1
    assert "Traceback" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("arguments", "host", "port"),
    [([], "127.0.0.1", 8000), (["--host", "0.0.0.0", "--port", "9000"], "0.0.0.0", 9000)],
)
def test_serve(monkeypatch: pytest.MonkeyPatch, arguments: list[str], host: str, port: int) -> None:
    """Launch Uvicorn with the configured host and port."""
    run = Mock()
    monkeypatch.setattr(uvicorn, "run", run)
    assert cli.main(["serve", *arguments]) == 0
    run.assert_called_once_with("kano.api:app", host=host, port=port)


def test_help_and_argument_errors(capsys: pytest.CaptureFixture) -> None:
    """Return normal argparse help and failure exit codes."""
    assert cli.main(["--help"]) == 0
    assert "Example: kano analyze" in capsys.readouterr().out
    assert cli.main(["analyze"]) == 2
    assert "csv_path" in capsys.readouterr().err


def test_serve_returns_uvicorn_failure_code(monkeypatch: pytest.MonkeyPatch) -> None:
    """Return Uvicorn's failure code if server startup exits early."""
    monkeypatch.setattr(uvicorn, "run", Mock(side_effect=SystemExit(1)))
    assert cli.main(["serve"]) == 1
