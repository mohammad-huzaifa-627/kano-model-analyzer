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
.\dist\kano.exe analyze survey.csv --out-dir kano_results
.\dist\kano.exe serve --host 127.0.0.1 --port 8000
```

Replace `survey.csv` with the path to your Google Forms survey export. The
analysis writes a results CSV and PNG charts to the specified output folder.
The API can be tested at `http://127.0.0.1:8000/docs` while the server is running.
