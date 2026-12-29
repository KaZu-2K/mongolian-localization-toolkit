from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .profiles import PROFILES


class DocumentError(ValueError):
    """Raised when an input cannot be read as a supported catalog."""


@dataclass(frozen=True)
class Catalog:
    texts: dict[str, str]
    contexts: dict[str, str]
    path: str
    format: str


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DocumentError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _json_catalog(path: Path) -> Catalog:
    try:
        document = json.loads(
            path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_object
        )
    except UnicodeDecodeError as exc:
        raise DocumentError(f"{path}: input is not valid UTF-8") from exc
    except json.JSONDecodeError as exc:
        raise DocumentError(f"{path}:{exc.lineno}:{exc.colno}: invalid JSON: {exc.msg}") from exc
    if not isinstance(document, dict):
        raise DocumentError(f"{path}: expected a JSON object mapping keys to strings")
    texts: dict[str, str] = {}
    contexts: dict[str, str] = {}
    for key, value in document.items():
        if not isinstance(key, str):
            raise DocumentError(f"{path}: every catalog key must be a string")
        if isinstance(value, str):
            texts[key] = value
        elif isinstance(value, dict) and isinstance(value.get("text"), str):
            texts[key] = value["text"]
            context = value.get("context", "")
            if not isinstance(context, str):
                raise DocumentError(f"{path}: context for {key} must be a string")
            contexts[key] = context
        else:
            raise DocumentError(
                f"{path}: value for {key} must be a string or an object with a string 'text'"
            )
    return Catalog(texts, contexts, str(path), "json")


def _csv_catalog(path: Path, locale: str, role: str, source_locale: str) -> Catalog:
    texts: dict[str, str] = {}
    contexts: dict[str, str] = {}
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except UnicodeDecodeError as exc:
        raise DocumentError(f"{path}: input is not valid UTF-8") from exc
    except OSError as exc:
        raise DocumentError(f"{path}: {exc}") from exc
    try:
        with handle:
            reader = csv.DictReader(handle, strict=True)
            fields = reader.fieldnames
            if not fields:
                raise DocumentError(f"{path}: CSV header is missing")
            if len(fields) != len(set(fields)):
                raise DocumentError(f"{path}: duplicate CSV column name")
            key_column = "keys" if "keys" in fields else "key" if "key" in fields else None
            value_column = source_locale if role == "source" else locale
            fallback = "source" if role == "source" else "target"
            if value_column not in fields and fallback in fields:
                value_column = fallback
            if key_column is None or value_column not in fields:
                raise DocumentError(
                    f"{path}: expected a key/keys column and a '{value_column}' text column"
                )
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DocumentError(f"{path}:{row_number}: row has more fields than the header")
                key, text = row.get(key_column), row.get(value_column)
                if key is None or not key:
                    raise DocumentError(f"{path}:{row_number}: key is empty")
                if key in texts:
                    raise DocumentError(f"{path}:{row_number}: duplicate key: {key}")
                if text is None:
                    raise DocumentError(f"{path}:{row_number}: missing {value_column} column value")
                texts[key] = text
                context = row.get("context", "")
                if context:
                    contexts[key] = context
    except csv.Error as exc:
        raise DocumentError(f"{path}: invalid CSV: {exc}") from exc
    return Catalog(texts, contexts, str(path), "csv")


def load_catalog(path: str | Path, locale: str, role: str, source_locale: str = "en") -> Catalog:
    file_path = Path(path)
    if role not in {"source", "target"}:
        raise DocumentError("catalog role must be 'source' or 'target'")
    if locale not in PROFILES:
        raise DocumentError(f"unsupported locale; available: {', '.join(PROFILES)}")
    if not isinstance(source_locale, str) or not re.fullmatch(
        r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", source_locale
    ):
        raise DocumentError("source locale must be a simple locale tag such as en or en-US")
    try:
        suffix = file_path.suffix.lower()
        if suffix == ".json":
            return _json_catalog(file_path)
        if suffix == ".csv":
            return _csv_catalog(file_path, locale, role, source_locale)
        raise DocumentError(f"{file_path}: supported file extensions are .json and .csv")
    except OSError as exc:
        raise DocumentError(f"{file_path}: {exc}") from exc


_PERCENT_PLACEHOLDER = re.compile(
    r"%(?:\([^)]+\)|\d+\$)?[-+#0 ']*(?:\d+|\*)?(?:\.(?:\d+|\*))?"
    r"[hlL]?[diouxXeEfFgGcrsa]"
)
_BRACE_PLACEHOLDER = re.compile(r"(?<!\{)\{(?:[A-Za-z_][\w.-]*|\d+)\}(?!\})")
_TAG = re.compile(r"<(/?)([A-Za-z][\w:-]*)(?:\s[^<>]*?)?(/?)>")
_GEOGRAPHIC_WOMB = re.compile(
    r"\b(?:mountain|hill|volcano|earth|valley|world)(?:'s|’s)\s+womb\b"
    r"|\bwomb\s+of\s+the\s+(?:mountain|hill|volcano|earth|valley|world)\b",
    re.IGNORECASE,
)
_WOMB = re.compile(r"\bwomb\b", re.IGNORECASE)
_UTERUS_MONGOLIAN = re.compile(r"умай", re.IGNORECASE)
_ANATOMICAL_CONTEXT = re.compile(
    r"\b(?:anatom|medical|biology|pregnan|uterus|organ|clinical|doctor|patient)\w*\b",
    re.IGNORECASE,
)


def _placeholders(text: str) -> Counter[str]:
    return Counter(_PERCENT_PLACEHOLDER.findall(text) + _BRACE_PLACEHOLDER.findall(text))


def _tag_errors(text: str) -> list[str]:
    stack: list[str] = []
    errors: list[str] = []
    for match in _TAG.finditer(text):
        closing, name, self_closing = match.groups()
        name = name.lower()
        if self_closing:
            continue
        if closing:
            if not stack or stack[-1] != name:
                errors.append(f"unexpected closing tag </{name}>")
            else:
                stack.pop()
        else:
            stack.append(name)
    errors.extend(f"unclosed tag <{name}>" for name in stack)
    return errors


def _tag_signature(text: str) -> Counter[str]:
    return Counter(
        f"{closing}{name.lower()}{'/' if self_closing else ''}"
        for closing, name, self_closing in _TAG.findall(text)
    )


def validate(source: Catalog, target: Catalog, locale: str) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    source_keys, target_keys = set(source.texts), set(target.texts)
    for key in sorted(source_keys - target_keys):
        issues.append(
            {
                "severity": "error",
                "code": "missing_key",
                "key": key,
                "message": "translation key is missing",
            }
        )
    for key in sorted(target_keys - source_keys):
        issues.append(
            {
                "severity": "error",
                "code": "extra_key",
                "key": key,
                "message": "translation key is absent from the source catalog",
            }
        )
    for key in sorted(source_keys & target_keys):
        original, translated = source.texts[key], target.texts[key]
        if not original.strip():
            issues.append(
                {
                    "severity": "error",
                    "code": "source_empty",
                    "key": key,
                    "message": "source text is empty",
                }
            )
        if not translated.strip():
            issues.append(
                {
                    "severity": "error",
                    "code": "target_empty",
                    "key": key,
                    "message": "translation is empty",
                }
            )
        if _placeholders(original) != _placeholders(translated):
            issues.append(
                {
                    "severity": "error",
                    "code": "placeholder_mismatch",
                    "key": key,
                    "message": "source and translation placeholders differ",
                }
            )
        source_markup, target_markup = _tag_errors(original), _tag_errors(translated)
        if source_markup:
            issues.append(
                {
                    "severity": "error",
                    "code": "source_markup",
                    "key": key,
                    "message": "; ".join(source_markup),
                }
            )
        if target_markup:
            issues.append(
                {
                    "severity": "error",
                    "code": "target_markup",
                    "key": key,
                    "message": "; ".join(target_markup),
                }
            )
        if _tag_signature(original) != _tag_signature(translated):
            issues.append(
                {
                    "severity": "error",
                    "code": "markup_mismatch",
                    "key": key,
                    "message": "source and translation markup tags differ",
                }
            )
        for field_name, text in (("source", original), ("target", translated)):
            if unicodedata.normalize("NFC", text) != text:
                issues.append(
                    {
                        "severity": "warning",
                        "code": "unicode_not_nfc",
                        "key": key,
                        "message": (
                            f"{field_name} is not NFC-normalized; no normalization was applied"
                        ),
                    }
                )
            if any(unicodedata.category(char) == "Cc" and char not in "\r\n\t" for char in text):
                issues.append(
                    {
                        "severity": "warning",
                        "code": "control_character",
                        "key": key,
                        "message": f"{field_name} contains a control character",
                    }
                )
    errors = sum(issue["severity"] == "error" for issue in issues)
    warnings = len(issues) - errors
    matched_nonempty = sum(
        key in target.texts and bool(target.texts[key].strip()) for key in source.texts
    )
    total = len(source.texts)
    return {
        "locale": locale,
        "clean": errors == 0,
        "errors": errors,
        "warnings": warnings,
        "total": total,
        "translated": matched_nonempty,
        "missing": total - matched_nonempty,
        "extra": len(target_keys - source_keys),
        "percent": round(matched_nonempty / total * 100 if total else 100.0, 2),
        "issues": issues,
    }


def coverage(source: Catalog, target: Catalog, locale: str) -> dict[str, Any]:
    report = validate(source, target, locale)
    return {
        key: report[key] for key in ("locale", "total", "translated", "missing", "extra", "percent")
    }


def compare(before: Catalog, after: Catalog, locale: str) -> dict[str, Any]:
    before_keys, after_keys = set(before.texts), set(after.texts)
    changed = [
        key for key in sorted(before_keys & after_keys) if before.texts[key] != after.texts[key]
    ]
    return {
        "locale": locale,
        "added": sorted(after_keys - before_keys),
        "removed": sorted(before_keys - after_keys),
        "changed": changed,
    }


def contextual_review(source: Catalog, target: Catalog) -> list[dict[str, str]]:
    flags: list[dict[str, str]] = []
    for key in sorted(set(source.texts) & set(target.texts)):
        original, translated = source.texts[key], target.texts[key]
        context = source.contexts.get(key, "")
        if _UTERUS_MONGOLIAN.search(translated) and _WOMB.search(original):
            if _GEOGRAPHIC_WOMB.search(original) and not _ANATOMICAL_CONTEXT.search(context):
                flags.append(
                    {
                        "key": key,
                        "source": original,
                        "target": translated,
                        "context": context,
                        "code": "contextual_anatomical_term",
                        "message": (
                            "Review whether this is a geographic metaphor or literal anatomy. "
                            "No wording is changed."
                        ),
                    }
                )
            elif not context.strip():
                flags.append(
                    {
                        "key": key,
                        "source": original,
                        "target": translated,
                        "context": context,
                        "code": "missing_context_for_polysemy",
                        "message": (
                            "The source term is polysemous and no context was supplied. "
                            "No wording is changed."
                        ),
                    }
                )
    return flags


def profile_report(locale: str) -> dict[str, Any]:
    if locale not in PROFILES:
        raise DocumentError(f"unsupported locale; available: {', '.join(PROFILES)}")
    profile = PROFILES[locale]
    return {
        "locale": locale,
        "name": profile["name"],
        "script": profile["script"],
        "sample": profile["sample"],
        "probe": profile["probe"],
        "scope": "Unicode and structural profile only; no linguistic or glyph-availability claim",
    }
