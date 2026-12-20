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
