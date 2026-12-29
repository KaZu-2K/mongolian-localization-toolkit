# Contributing

Thanks for helping improve `mnloc`.

## Development setup

- Use Python 3.11 or newer.
- Install locally with `python -m pip install -e .`.
- Run `python -m unittest discover -s tests -v`.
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

