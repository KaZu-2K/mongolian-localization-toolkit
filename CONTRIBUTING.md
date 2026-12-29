# Contributing

Thanks for helping improve `mnloc`.

## Development setup

- Use Python 3.11 or newer.
- Install locally with `py -3.11 -m pip install -e ".[dev]"` on Windows, or `python -m pip install -e ".[dev]"` inside a Python 3.11+ virtual environment.
- Run `py -3.11 -m unittest discover -s tests -v` on Windows, or `python -m unittest discover -s tests -v` inside that virtual environment.
- Add tests for behavioral changes. Keep fixtures synthetic and small.

## Changes

- Keep the runtime dependency-free unless a clear need is discussed in an issue.
- Preserve source files by default; review features must not rewrite translations.
- Keep diagnostics actionable and include the affected key.
- Document supported formats and limitations accurately.
- Do not add game assets, copyrighted dialogue, proprietary translation data, private API material, credentials, or personal data.
- Do not submit generated or unrelated bulk changes.

## Pull requests

Describe the problem, the approach, and the checks you ran. For parser or heuristic changes, include both a positive case and a case that must not be flagged.

### Small example: preserve a named placeholder

- Expected behavior: validating a translation that removes `{name}` reports `placeholder_mismatch` at `welcome` and exits with code `1`.
- Fixtures: `examples/source.json` and `examples/broken-mn.json`.
- Regression coverage: the placeholder fixture check in `tests/test_core.py`.
- Test command from the repository root: `py -3.11 -m unittest discover -s tests -p "test_core.py" -v`.

