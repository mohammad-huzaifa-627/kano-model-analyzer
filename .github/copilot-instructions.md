# Copilot instructions

- At the start of a session, read the three files in `status/` to see what is built and what remains. At the end of a session, update ONLY the status file for the area you are working on: tick finished items and add at most 3 short notes. Keep each status file under 30 lines.
- Follow the contracts in `models.py` and the stub signatures; never change them without telling the user.
- Type hints and docstrings on every function. Meaningful names. Small functions. No magic numbers.
- Core modules (`classifier`, `analysis`, `loader`, `charts`, `exporter`, `report`) never call `print()` or `input()` and never read `sys.argv`. Only `cli.py` talks to the terminal.
- Defensive programming: validate inputs, raise the custom exceptions with clear messages (which row, column, value), never crash with a raw traceback on bad input.
- Use `pathlib` for all paths. Must work on Windows, Linux and macOS.
- Every public function gets pytest tests. Run `ruff check` and `pytest` before finishing.
- Only edit the files owned by the current task. Several people work on the same branch at once.
- NEVER run git commands (no init, add, commit, pull, push, branch). The user does all git steps.
