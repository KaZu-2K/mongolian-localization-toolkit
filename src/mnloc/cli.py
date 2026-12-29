from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .core import (
    DocumentError,
    compare,
    contextual_review,
    coverage,
    load_catalog,
    profile_report,
    validate,
)
from .profiles import PROFILES


def _configure_console() -> None:
    # Preserve diagnostics on legacy Windows consoles that cannot encode Cyrillic.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def _add_pair_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("source")
    parser.add_argument("translation")
    parser.add_argument("--locale", default="mn", choices=tuple(PROFILES))
    parser.add_argument("--source-locale", default="en")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mnloc",
        description="Read-only checks for JSON and locale-column CSV translation catalogs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate_parser = subparsers.add_parser(
        "validate", help="compare source and translation catalogs"
    )
    _add_pair_options(validate_parser)
    validate_parser.add_argument("--format", choices=("text", "json"), default="text")
    validate_parser.add_argument(
        "--fail-on", choices=("error", "warning", "never"), default="error"
    )

    coverage_parser = subparsers.add_parser(
        "coverage", help="report translated, missing, and extra keys"
    )
    _add_pair_options(coverage_parser)
    coverage_parser.add_argument("--format", choices=("text", "json"), default="text")

    compare_parser = subparsers.add_parser("compare", help="compare two translation snapshots")
    compare_parser.add_argument("before")
    compare_parser.add_argument("after")
    compare_parser.add_argument("--locale", default="mn", choices=tuple(PROFILES))
    compare_parser.add_argument("--source-locale", default="en")
    compare_parser.add_argument("--format", choices=("text", "json"), default="text")

    review_parser = subparsers.add_parser("review", help="flag narrow contextual risks for a human")
    _add_pair_options(review_parser)
    review_parser.add_argument("--format", choices=("text", "json"), default="text")

    profile_parser = subparsers.add_parser("profile", help="show a structural locale profile")
    profile_parser.add_argument("locale", choices=tuple(PROFILES))
    profile_parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def _print_json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def _load_pair(args: argparse.Namespace):
    return (
        load_catalog(args.source, args.locale, "source", args.source_locale),
        load_catalog(args.translation, args.locale, "target", args.source_locale),
    )


def main(argv: list[str] | None = None) -> int:
    _configure_console()
    args = _parser().parse_args(argv)
    try:
        if args.command == "profile":
            report = profile_report(args.locale)
            if args.format == "json":
                _print_json(report)
            else:
                print(f"{report['locale']}: {report['name']} ({report['script']})")
                print(f"Probe: {report['probe']} | scope: Unicode and structure only")
            return 0

        if args.command == "compare":
            before = load_catalog(args.before, args.locale, "target", args.source_locale)
            after = load_catalog(args.after, args.locale, "target", args.source_locale)
            report = compare(before, after, args.locale)
            if args.format == "json":
                _print_json(report)
            else:
                print(
                    f"Added: {len(report['added'])}; removed: {len(report['removed'])}; "
                    f"changed: {len(report['changed'])}"
                )
            return 0

        source, target = _load_pair(args)
        if source.format != target.format:
            raise DocumentError("source and translation must use the same format")

        if args.command == "coverage":
            report = coverage(source, target, args.locale)
            if args.format == "json":
                _print_json(report)
            else:
                print(
                    f"{report['translated']}/{report['total']} translated "
                    f"({report['percent']:.2f}%); missing: {report['missing']}; "
                    f"extra: {report['extra']}"
                )
            return 0

        if args.command == "review":
            flags = contextual_review(source, target)
            report = {"locale": args.locale, "review_required": len(flags), "flags": flags}
            if args.format == "json":
                _print_json(report)
            elif not flags:
                print(
                    "No configured contextual flags found. This is not a linguistic quality score."
                )
            else:
                for flag in flags:
                    print(f"review {flag['code']} [{flag['key']}]: {flag['message']}")
                print(f"Review flags: {len(flags)}. Text was not changed.")
            return 0

        report = validate(source, target, args.locale)
        if args.format == "json":
            _print_json(report)
        else:
            print(
                f"Locale: {report['locale']} | "
                f"translated: {report['translated']}/{report['total']} "
                f"({report['percent']:.2f}%) | errors: {report['errors']} | "
                f"warnings: {report['warnings']}"
            )
            for issue in report["issues"]:
                print(f"{issue['severity']} {issue['code']} [{issue['key']}]: {issue['message']}")
            if not report["issues"]:
                print("No structural issues found.")
        if args.fail_on == "never":
            return 0
        if report["errors"]:
            return 1
        if args.fail_on == "warning" and report["warnings"]:
            return 1
        return 0
    except (DocumentError, UnicodeDecodeError) as exc:
        print(f"mnloc: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
