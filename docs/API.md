# Python API

The Python API lives in `mnloc.core`. Version `0.x` does not promise a stable API across minor releases; the CLI is the primary public interface.

- `load_catalog(path, locale, role, source_locale="en")` returns a read-only-use `Catalog` with `texts`, `contexts`, `path`, and `format` fields. It does not modify the input.
- `validate(source, target, locale)` returns a JSON-serializable report with error and warning counts and issues keyed to source entries.
- `coverage(source, target, locale)` returns translation counts and percentage.
- `compare(before, after, locale)` compares target snapshots.
- `contextual_review(source, target)` returns review flags that preserve key, source, target, and context. It never changes text.
- `profile_report(locale)` describes the structural profile and its explicit limits.

`DocumentError` represents invalid or unsupported document structure. File reads can also raise `UnicodeDecodeError` for invalid CSV bytes; the CLI converts both to exit status `2`.

