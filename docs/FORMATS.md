# Supported formats

## JSON

The file is a UTF-8 JSON object whose values are strings or objects containing `text` and optional `context`. Duplicate object keys are rejected before JSON parsing can silently keep only one value. Key order is preserved in the loaded catalog. The tool does not write or normalize JSON.

## Locale-column CSV

The implemented subset uses a `keys` or `key` column and one text column. For a source/translation pair, the source column defaults to `en` and the translation column is selected by `--locale`. An optional `context` column is read from the source file. Both split files and one file containing multiple locale columns are supported. Python's CSV parser handles quoting and multiline cells. Duplicate keys and duplicate headers are errors.

The examples use Godot-style translation columns such as `keys,en,mn`, and also include a split source/target pair. They demonstrate compatible CSV structure only; the Godot editor/importer has not been exercised by the CLI tests.

## Formatting limits

- Brace placeholders: `{name}` and `{0}`.
- Common printf placeholders: `%s`, `%1$s`, `%d`, `%(name)s`.
- `%%` is treated as a literal printf escape. Doubled braces such as `{{name}}` are treated as literal text, not a placeholder.
- Placeholder order may change; token counts and identities must remain equal.
- Simple paired/self-closing tags are checked for balance and matching tag inventory. This is not a full markup parser.
- ICU MessageFormat, Qt positional syntax, plural semantics, engine-specific macros, and arbitrary CSV schemas are not supported.

