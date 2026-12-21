"""Build a single-file Kano command-line executable with PyInstaller."""

import argparse
import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    """Build the executable and return PyInstaller's exit code."""
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist-dir", type=Path, default=root / "dist")
    parser.add_argument("--build-dir", type=Path, default=root / "build")
    args = parser.parse_args(argv)
    build_dir = args.build_dir.resolve()
    build_dir.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--console",
        "--name",
        "kano",
        "--noconfirm",
        "--paths",
        str(root / "src"),
        "--distpath",
        str(args.dist_dir.resolve()),
        "--workpath",
        str(build_dir),
        "--specpath",
        str(build_dir),
        "--hidden-import",
        "matplotlib.backends.backend_agg",
        "--hidden-import",
        "kano.api",
        "--hidden-import",
        "httpx",
        "--hidden-import",
        "bs4",
        "--collect-submodules",
        "uvicorn",
        str(root / "src" / "kano" / "cli.py"),
    ]
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
