"""Command-line application interface."""

import argparse
import sys
import traceback
from pathlib import Path

from kano import analysis, exporter, loader, report
from kano.exceptions import KanoError


def _build_parser() -> argparse.ArgumentParser:
    """Define the supported commands and their arguments."""
    parser = argparse.ArgumentParser(
        prog="kano",
        description="Analyze Kano survey responses and rank product features.",
        epilog="Example: kano analyze survey.csv --out-dir kano_results",
    )
    parser.add_argument("--debug", action="store_true", help="Show unexpected error tracebacks")
    commands = parser.add_subparsers(dest="command", required=True)

    analyze = commands.add_parser("analyze", help="Analyze a Google Forms CSV survey")
    analyze.add_argument("csv_path", type=Path, help="Path to the survey CSV file")
    analyze.add_argument("--out-dir", type=Path, default=Path("kano_results"), help="Output folder")
    analyze.add_argument("--no-charts", action="store_true", help="Skip exporting PNG charts")
    analyze.add_argument(
        "--debug",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Show unexpected error tracebacks",
    )

    serve = commands.add_parser("serve", help="Start the Kano HTTP API")
    serve.add_argument("--host", default="127.0.0.1", help="Server host (default: 127.0.0.1)")
    serve.add_argument("--port", type=int, default=8000, help="Server port (default: 8000)")
    serve.add_argument(
        "--debug",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Show unexpected error tracebacks",
    )
    return parser


def _analyze(args: argparse.Namespace) -> None:
    """Run the survey pipeline and display/export the ranked results."""
    survey = loader.load_survey(args.csv_path)
    results = analysis.rank_features(analysis.analyze_survey(survey))
    print(report.format_summary_table(results))
    for warning in survey.warnings:
        print(f"Warning: {warning}", file=sys.stderr)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    exporter.export_results_csv(results, args.out_dir / "results.csv")
    if not args.no_charts:
        exporter.export_charts(results, args.out_dir)


def _serve(args: argparse.Namespace) -> None:
    """Start Uvicorn only when the API command is selected."""
    import uvicorn

    uvicorn.run("kano.api:app", host=args.host, port=args.port)


def main(argv: list[str] | None = None) -> int:
    """Run the command-line application and return its process exit code."""
    try:
        args = _build_parser().parse_args(argv)
    except SystemExit as error:
        return int(error.code or 0)

    try:
        if args.command == "analyze":
            _analyze(args)
        else:
            _serve(args)
    except KanoError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except SystemExit as error:
        return int(error.code or 0)
    except Exception as error:
        if args.debug:
            traceback.print_exc()
        else:
            print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
