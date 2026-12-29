# Architecture

`mnloc` is a small Python package with no runtime dependencies.

- `profiles.py` lists eight supported structural locale profiles and original Unicode probes.
- `core.py` loads UTF-8 JSON and locale-column CSV, rejects duplicate keys, validates paired catalogs, computes coverage and differences, and emits a narrow report-only contextual flag.
- `cli.py` formats human or JSON output and maps clean data, findings, and invalid input to stable exit codes.
- `tests/` uses Python's standard `unittest` framework and synthetic catalogs.

The package is read-only and has no network behavior. The web demo is a separate browser-local educational subset. Neither the CLI nor demo is a general translation-quality evaluator.

