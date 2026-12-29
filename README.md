# Mongolian Localization Toolkit

`mnloc` is a small, read-only command-line validator for JSON and locale-column CSV translation catalogs. It checks key coverage, placeholders, basic tags, Unicode conditions, and a narrow contextual risk for human review.

## Why localization developers need it

Localization data combines translated text with keys, placeholders, markup, and line breaks. A translation can read well and still break a runtime format string. Mongolian projects also need reliable Unicode handling for Cyrillic characters such as **Ө ө Ү ү**. `mnloc` catches mechanical mismatches and points to the affected key; it does not score linguistic quality or rewrite files.

## Install

Python 3.11 or newer is required. The runtime has no third-party dependencies.
PyPI publication is pending. Install the verified v0.1.0 wheel from the GitHub release:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.0/mongolian_localization_toolkit-0.1.0-py3-none-any.whl#sha256=4d3bed8ebff96a36aed7989907d13d27ad5c4d2a9247b14e34f38d20cc04a537"
.\.venv\Scripts\mnloc.exe --help
```

From a source checkout:

```powershell
py -3.11 -m pip install -e ".[dev]"
py -3.11 -m unittest discover -s tests -v
```

## Five-minute workflow

1. Keep a source catalog and a translation catalog with stable matching keys.
2. Run validation, fix reported errors in the translation file, and rerun it.
3. Check coverage before handing the catalog to the next tool.

```powershell
.\.venv\Scripts\mnloc.exe validate examples/source.json examples/mn.json --locale mn
Locale: mn | translated: 4/4 (100.00%) | errors: 0 | warnings: 0
No structural issues found.

.\.venv\Scripts\mnloc.exe validate examples/source.json examples/broken-mn.json --locale mn
Locale: mn | translated: 4/4 (100.00%) | errors: 1 | warnings: 0
error placeholder_mismatch [welcome]: source and translation placeholders differ

.\.venv\Scripts\mnloc.exe coverage examples/source.json examples/mn.json
4/4 translated (100.00%); missing: 0; extra: 0
```

Fixing `welcome` by restoring `{name}` makes validation clean. The command never edits either input. The sample wording and data are original synthetic fixtures.

For a Godot-style locale-column CSV subset:

```powershell
.\.venv\Scripts\mnloc.exe validate examples/godot-source.csv examples/godot-mn.csv --locale mn --source-locale en
.\.venv\Scripts\mnloc.exe validate examples/godot-source.csv examples/godot-broken-mn.csv --locale mn --source-locale en --format json
```

The CSV fixtures demonstrate columns `keys,en` and `keys,mn`, quoted commas, reordered positional placeholders, and multiline text. `examples/godot-table.csv` is a single locale-column table: pass the same file as both source and translation so `--source-locale en` and `--locale mn` select distinct columns. This is a format-only example; a Godot engine import was not part of the CLI contract.

## Input formats

### Flat JSON

```json
{
  "welcome": "Welcome, {name}!",
  "status": {"text": "Ready", "context": "button label"}
}
```

The top-level object maps stable string keys to strings. The object form supplies optional context through `text` and `context`. Duplicate keys are rejected while parsing. UTF-8 and UTF-8 with BOM are accepted.

### Locale-column CSV

Source: `keys,en,context`; translation: `keys,mn`. The first column can be named `key` or `keys`. The tool uses Python's CSV reader for quoted commas and multiline cells. It reads and validates; it does not convert or save the files. See [supported formats](docs/FORMATS.md).

## Commands and exit codes

```text
mnloc validate SOURCE TRANSLATION [--locale mn] [--source-locale en] [--format text|json] [--fail-on error|warning|never]
mnloc coverage SOURCE TRANSLATION [--locale mn] [--source-locale en] [--format text|json]
mnloc compare BEFORE AFTER [--locale mn] [--source-locale en] [--format text|json]
mnloc review SOURCE TRANSLATION [--locale mn] [--source-locale en] [--format text|json]
mnloc profile LOCALE [--format text|json]
```

- `0`: clean validation or successful report.
- `1`: validation found errors, or warnings when `--fail-on warning` is used.
- `2`: invalid input, unsupported file extension/locale, or unreadable file.
- `--fail-on never` reports findings but returns `0`.

Warnings are separate from errors. Unicode normalization is reported only; no normalization is applied. Comparison reports added, removed, and changed translation keys. `review` reports a small contextual risk and never changes wording.

## Language profiles

The structural profiles have passing and intentionally failing synthetic samples for `mn`, `kk`, `uk`, `ru`, `ky`, `ja`, `ko`, and Simplified Chinese `zh` (`zh-Hans`). They do not assert that a string is linguistically correct, require a character in every sentence, or verify font glyph availability. The tested Unicode markers and limits are in [language profiles](docs/PROFILES.md).

## What it does not do

- It does not translate, rewrite, normalize, extract or package project files.
- It does not access MNPlay or any network service.
- It does not parse PO, YAML, XML, XLIFF, game-specific formats, or arbitrary CSV schemas.
- Its tag check covers simple paired/self-closing tags, not every HTML/XML grammar.
- Its placeholder check covers common Python-style braces and printf tokens; it does not claim ICU or engine-specific format support.
- Contextual review covers a narrow English `womb` / Mongolian `умай` risk. A flag is a prompt for a human, not a verdict.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [docs/TESTING.md](docs/TESTING.md). Do not attach game assets, copyrighted dialogue, production translations, credentials, internal API material, or private project data to issues.

The synthetic benchmark method, measured run, and limits are documented in [docs/BENCHMARKS.md](docs/BENCHMARKS.md).

## License and provenance

Original code is released under the MIT License. No HQ source code or third-party source is included. Runtime dependencies are Python's standard library; build and lint tools are development-only. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

