# Kano Model Analyzer

Kano Model Analyzer is a Python command-line tool for classifying survey answers
with the Kano Model and ranking product features.

## Setup on Windows

From the project directory, create and activate a virtual environment, then install
the project and development dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run tests

```powershell
pytest
```

## Command line

After installation, run the `kano` command to use the application.

## Features

Suggest candidate product features by scraping one or more web pages:

```powershell
kano suggest https://example.com/product --out candidates.csv --max-concurrent 5
```

The command lists candidate features and can export them with their source URLs.

## Course requirements and where they live

| Requirement | Location |
| --- | --- |
| Modular programming (one module per job) | `src/kano/` |
| Web scraping | `src/kano/scraper.py` |
| Async | `src/kano/scraper.py` (`fetch_all`) |
| Clean code (ruff, type hints, docstrings) | `pyproject.toml`, `src/kano/` |
| Defensive programming (loader validation, custom exceptions, URL checks) | `src/kano/loader.py`, `src/kano/exceptions.py`, `src/kano/scraper.py` |
| API | `src/kano/api.py` (FastAPI) |
| Dependency and package managers | `pyproject.toml`, pip |
| `.py` files and Windows executable | Python source in `src/kano/`; Windows build instructions below |

## Build the Windows executable

With the virtual environment activated and development dependencies installed, run:

```powershell
python build_exe.py
```

PyInstaller creates the single-file executable at `dist\kano.exe`. The CLI is
its entry point, so a server is only started when you use the `serve` command.

To test the executable, run:

```powershell
.\dist\kano.exe --help
.\dist\kano.exe suggest --help
.\dist\kano.exe analyze survey.csv --out-dir kano_results
.\dist\kano.exe serve --host 127.0.0.1 --port 8000
```

Replace `survey.csv` with the path to your Google Forms survey export. The
analysis writes a results CSV and PNG charts to the specified output folder.
The API can be tested at `http://127.0.0.1:8000/docs` while the server is running.

## Linux

To run Kano Model Analyzer from source:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
kano analyze survey.csv
```

To build a single-file Linux executable on Linux:

```bash
./release/build_linux.sh
```

The binary is created at `dist/kano`.

## Releases

Download the Windows zip or Linux tarball from the repository's GitHub Releases
page. On Windows, double-click `Kano-Launcher.bat` or drag a CSV file onto it.
On Linux, run `./install-menu-entry.sh` once and open Kano Analyzer from the app
menu, or run `./kano-launcher.sh` in a terminal. See `USAGE.txt` in each package
for launcher details.

To create a release, tag and push the version; GitHub Actions builds both packages
and publishes the GitHub Release:

```bash
git tag v1.0.0
git push origin v1.0.0
```
