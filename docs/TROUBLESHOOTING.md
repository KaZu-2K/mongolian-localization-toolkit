# Troubleshooting

## `mnloc` is not recognized

Check that the Python environment where the package was installed is active. Run `py -m pip show mongolian-localization-toolkit` on Windows or `python -m pip show mongolian-localization-toolkit` on Linux, then reopen the terminal if the Scripts directory was added to PATH during installation.

## Invalid JSON or CSV

Use UTF-8 text. JSON must be an object with string values or `{ "text": "...", "context": "..." }` values. CSV needs a `keys`/`key` field and the requested locale column. A CSV field containing a newline or comma must be quoted according to standard CSV rules.

## Placeholder mismatch

Compare source and target tokens, including repeated placeholders. Positional printf placeholders can be reordered when their identities are preserved. Literal printf `%%` and doubled braces are not interpreted as placeholders. Check the target file directly; `mnloc` does not repair it.

## Unicode warning

`unicode_not_nfc` is a warning. The tool does not normalize text. Review the string and apply any normalization deliberately in your own editor or pipeline.

## Exit status

`0` means no configured failure; `1` means findings at the chosen threshold; `2` means the input could not be processed. JSON output is available with `--format json`.

