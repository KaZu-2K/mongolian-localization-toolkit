# Catalog workflows

These examples validate existing catalogs; `mnloc` does not convert or export files.

## 1. JSON application catalog

Keep stable keys in the source and target files. Export or copy each language catalog from the application workflow, then validate and review coverage:

```powershell
mnloc validate examples/source.json examples/mn.json --locale mn
mnloc coverage examples/source.json examples/mn.json --locale mn
```

The broken sample removes `{name}` at key `welcome`. The report identifies that key. Add the placeholder back in the translation editor and rerun validation. Inputs remain unchanged.

## 2. Godot-style locale-column CSV

Use a CSV table whose first field is `keys` and whose language columns are locale tags, for example `keys,en,mn`. The source and target may be selected from the same file:

```powershell
mnloc validate examples/godot-table.csv examples/godot-table.csv --locale mn --source-locale en
mnloc validate examples/godot-broken-table.csv examples/godot-broken-table.csv --locale mn --source-locale en --format json
```

The sample has quoted multiline cells and a reordered positional placeholder. The CLI tests confirm that the text survives CSV parsing and that the broken sample is detected. This is a tested format workflow, not an engine-level Godot import test.

## Consumer CI

Until PyPI publication is available, a consumer repository can install the exact released wheel with its SHA-256 pin and add a read-only check:

```yaml
name: Localization QA
on:
  pull_request:
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.11"
      - run: python -m pip install --disable-pip-version-check --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.1/mongolian_localization_toolkit-0.1.1-py3-none-any.whl#sha256=83f5d381adb75f81326e86186fd1929508bbcf2957eb1264a85392458c8ef75f"
      - run: mnloc validate source.json translations/mn.json --locale mn
```

The example is format-agnostic about the consumer's export step; it runs only the tested validator against checked-in files. The install line was exercised from the public v0.1.1 wheel in a fresh Python 3.11 virtual environment. Replace it with the versioned PyPI install after that package is published.

