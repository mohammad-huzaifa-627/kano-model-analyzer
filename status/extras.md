# extras status
Owner files: scraper.py, cli.py, build_exe.py, release/, README.md, .gitattributes, workflow
## Feature extraction
- [x] Web scraping and feature extraction
- [x] Asynchronous fetching and URL validation
- [x] Suggest command and CSV export
- [x] Tests
## Linux and Windows releases
- [x] Shared PyInstaller build and Linux build script
- [x] Windows/Linux launchers and Linux menu installer
- [x] Release workflow, packages, and documentation
- [x] Linux binary, launchers, CSV/PNG paths, and menu entry verified locally
- [x] Ruff check and pytest (104 passed)
Notes:
- Workflow YAML and shell syntax verified locally.
- Windows build/package awaits CI; Windows launcher is not locally tested.
- Backslash in source is filename sanitization, not path construction.
