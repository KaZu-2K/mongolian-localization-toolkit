# Testing

Run the tests and style checks:

```powershell
py -m unittest discover -s tests -v
ruff check src tests
ruff format --check src tests
```

Build and inspect distributions:

```powershell
py -m build --sdist --wheel
py -m twine check --strict dist/*
```

Tests cover duplicate keys/headers, invalid encodings, corrupted data, empty/missing/extra keys, printf and brace placeholders, valid placeholder reordering/repetition, literal braces, printf escapes, basic markup, multiline CSV cells, normalization warnings, read-only inputs, eight passing/failing profiles, contextual flag and non-flag examples, exit codes, and a 10,000-entry synthetic catalog. CI tests Windows and Linux with supported Python minors.

