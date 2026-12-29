import hashlib
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from mnloc.cli import main
from mnloc.core import (
    Catalog,
    DocumentError,
    compare,
    contextual_review,
    coverage,
    load_catalog,
    profile_report,
    validate,
)
from mnloc.profiles import PROFILES

EXAMPLES = Path(__file__).parents[1] / "examples"


class ToolkitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8", newline="")
        return path

    def pair(self, source_text, target_text, suffix=".json", locale="mn"):
        if suffix == ".csv":
            source_name = self.write("source.csv", source_text)
            target_name = self.write("target.csv", target_text)
        else:
            source_name = self.write("source.json", source_text)
            target_name = self.write("target.json", target_text)
        return (
            load_catalog(source_name, locale, "source"),
            load_catalog(target_name, locale, "target"),
        )

    def test_json_clean_fixture_and_read_only_behavior(self):
        source_path = EXAMPLES / "source.json"
        target_path = EXAMPLES / "mn.json"
        before = [hashlib.sha256(path.read_bytes()).digest() for path in (source_path, target_path)]
        source = load_catalog(source_path, "mn", "source")
        target = load_catalog(target_path, "mn", "target")
        result = validate(source, target, "mn")
        after = [hashlib.sha256(path.read_bytes()).digest() for path in (source_path, target_path)]
        self.assertTrue(result["clean"])
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["percent"], 100.0)
        self.assertEqual(before, after)

    def test_broken_fixture_identifies_missing_placeholder(self):
        source = load_catalog(EXAMPLES / "source.json", "mn", "source")
        target = load_catalog(EXAMPLES / "broken-mn.json", "mn", "target")
        result = validate(source, target, "mn")
        self.assertFalse(result["clean"])
        self.assertIn(
            {
                "severity": "error",
                "code": "placeholder_mismatch",
                "key": "welcome",
                "message": "source and translation placeholders differ",
            },
            result["issues"],
        )

    def test_key_missing_extra_and_empty_are_errors(self):
        source = Catalog({"missing": "A", "empty": "B"}, {}, "source", "json")
        target = Catalog({"empty": "", "extra": "C"}, {}, "target", "json")
        codes = {issue["code"] for issue in validate(source, target, "mn")["issues"]}
        self.assertTrue({"missing_key", "extra_key", "target_empty"}.issubset(codes))

    def test_duplicate_json_key_is_rejected_before_dict_creation(self):
        path = self.write("duplicate.json", '{"greeting":"one","greeting":"two"}')
        with self.assertRaisesRegex(DocumentError, "duplicate JSON key: greeting"):
            load_catalog(path, "mn", "source")

    def test_invalid_json_utf8_and_corruption_are_rejected(self):
        invalid_utf8 = self.root / "invalid.json"
        invalid_utf8.write_bytes(b'{"welcome":"\xff"}')
        with self.assertRaisesRegex(DocumentError, "not valid UTF-8"):
            load_catalog(invalid_utf8, "mn", "source")
        corrupt = self.write("corrupt.json", '{"welcome":')
        with self.assertRaisesRegex(DocumentError, "invalid JSON"):
            load_catalog(corrupt, "mn", "source")

    def test_placeholder_reordering_repetition_and_printf_escapes(self):
        source, target = self.pair(
            json.dumps({"line": "Hi %1$s, then %2$s and %2$s; 100%%; {{name}}."}),
            json.dumps({"line": "%2$s-ийн дараа %1$s, %2$s; 100%%; {{name}}."}),
        )
        self.assertTrue(validate(source, target, "mn")["clean"])
        source, target = self.pair(
            json.dumps({"line": "Try {name} and {name}."}),
            json.dumps({"line": "Оролдоно уу {name}."}),
        )
        self.assertIn(
            "placeholder_mismatch",
            {issue["code"] for issue in validate(source, target, "mn")["issues"]},
        )

    def test_markup_balance_and_equivalent_tags(self):
        source, target = self.pair(
            json.dumps({"line": "<b>Ready</b> <i>now</i>"}),
            json.dumps({"line": "<i>одоо</i> <b>бэлэн</b>"}),
        )
        self.assertTrue(validate(source, target, "mn")["clean"])
        source, target = self.pair(
            json.dumps({"line": "<b>Ready</b>"}), json.dumps({"line": "<b>Бэлэн"})
        )
        codes = {issue["code"] for issue in validate(source, target, "mn")["issues"]}
        self.assertIn("target_markup", codes)
        self.assertIn("markup_mismatch", codes)

    def test_normalization_is_warning_and_never_mutates(self):
        source, target = self.pair(json.dumps({"line": "Cafe"}), json.dumps({"line": "Cafe\u0301"}))
        result = validate(source, target, "mn")
        self.assertTrue(result["clean"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(target.texts["line"], "Cafe\u0301")

    def test_godot_csv_subset_handles_quoted_multiline_and_reordering(self):
        source = load_catalog(EXAMPLES / "godot-source.csv", "mn", "source")
        target = load_catalog(EXAMPLES / "godot-mn.csv", "mn", "target")
        result = validate(source, target, "mn")
        self.assertTrue(result["clean"], result["issues"])
        self.assertEqual(source.texts["multiline"], "First line\nSecond line")
        self.assertEqual(target.texts["multiline"], "Эхний мөр\nХоёр дахь мөр")

    def test_single_godot_locale_table_reads_source_and_target_columns(self):
        path = EXAMPLES / "godot-table.csv"
        source = load_catalog(path, "mn", "source", "en")
        target = load_catalog(path, "mn", "target", "en")
        self.assertTrue(validate(source, target, "mn")["clean"])
        self.assertEqual(target.texts["welcome"], "Тавтай морил, {name}!")

    def test_csv_duplicate_keys_and_invalid_shape_are_rejected(self):
        duplicate = self.write("dup.csv", "keys,en\na,One\na,Two\n")
        with self.assertRaisesRegex(DocumentError, "duplicate key: a"):
            load_catalog(duplicate, "mn", "source")
        malformed = self.write("malformed.csv", "wrong,header\na,One\n")
        with self.assertRaisesRegex(DocumentError, "expected a key/keys column"):
            load_catalog(malformed, "mn", "source")

    def test_csv_bad_utf8_is_rejected(self):
        path = self.root / "bad.csv"
        path.write_bytes(b"keys,en\na,\xff\n")
        with self.assertRaises(UnicodeDecodeError):
            load_catalog(path, "mn", "source")

    def test_all_eight_profiles_have_passing_and_failing_synthetic_samples(self):
        source = Catalog({"welcome": "Welcome, {name}!"}, {}, "source", "json")
        sample_data = json.loads(
            (EXAMPLES / "language-profile-samples.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(sample_data), set(PROFILES))
        for locale, profile in PROFILES.items():
            with self.subTest(locale=locale):
                self.assertEqual(profile_report(locale)["locale"], locale)
                passing = Catalog({"welcome": sample_data[locale]["pass"]}, {}, "pass", "json")
                failing = Catalog({"welcome": sample_data[locale]["broken"]}, {}, "broken", "json")
                self.assertTrue(validate(source, passing, locale)["clean"])
                self.assertIn(
                    "placeholder_mismatch",
                    {issue["code"] for issue in validate(source, failing, locale)["issues"]},
                )

    def test_mongolian_and_language_specific_codepoints(self):
        self.assertEqual([ord(ch) for ch in "ӨөҮү"], [0x04E8, 0x04E9, 0x04AE, 0x04AF])
        self.assertIn("ә", PROFILES["kk"]["probe"])
        self.assertTrue(all(ch in PROFILES["uk"]["probe"] for ch in "ЄіЇґ"))
        self.assertIn("Ёё", PROFILES["ru"]["probe"])
        self.assertIn("Ңң", PROFILES["ky"]["probe"])
        self.assertIn("かな漢字", PROFILES["ja"]["probe"])
        self.assertIn("한글", PROFILES["ko"]["probe"])
        self.assertEqual(PROFILES["zh"]["script"], "Simplified Chinese")
        self.assertIn("！", PROFILES["zh"]["probe"])

    def test_contextual_review_flags_geographic_metaphor_but_not_literal_anatomy(self):
        source = load_catalog(EXAMPLES / "source-review.json", "mn", "source")
        target = load_catalog(EXAMPLES / "mn-review.json", "mn", "target")
        flags = contextual_review(source, target)
        self.assertEqual([flag["key"] for flag in flags], ["location.title"])
        self.assertEqual(flags[0]["source"], "Mountain's Womb")
        self.assertEqual(flags[0]["target"], "Уулын умай")
        self.assertIn("geographic landmark", flags[0]["context"])

    def test_coverage_compare_and_large_dataset(self):
        source = Catalog({"a": "A", "b": "B"}, {}, "source", "json")
        target = Catalog({"a": "А", "extra": "В"}, {}, "target", "json")
        report = coverage(source, target, "mn")
        self.assertEqual(
            (report["total"], report["translated"], report["missing"], report["extra"]),
            (2, 1, 1, 1),
        )
        diff = compare(
            Catalog({"a": "old"}, {}, "before", "json"),
            Catalog({"a": "new", "b": "Б"}, {}, "after", "json"),
            "mn",
        )
        self.assertEqual(diff, {"locale": "mn", "added": ["b"], "removed": [], "changed": ["a"]})
        large = Catalog({f"k{i}": f"Source {i}" for i in range(10_000)}, {}, "source", "json")
        translated = Catalog(
            {f"k{i}": f"Орчуулга {i}" for i in range(10_000)}, {}, "target", "json"
        )
        self.assertEqual(validate(large, translated, "mn")["percent"], 100.0)

    def test_cli_exit_codes_for_clean_findings_and_invalid_input(self):
        with redirect_stdout(StringIO()):
            clean = main(
                [
                    "validate",
                    str(EXAMPLES / "source.json"),
                    str(EXAMPLES / "mn.json"),
                    "--locale",
                    "mn",
                ]
            )
            findings = main(
                [
                    "validate",
                    str(EXAMPLES / "source.json"),
                    str(EXAMPLES / "broken-mn.json"),
                    "--locale",
                    "mn",
                ]
            )
            invalid = main(
                [
                    "validate",
                    str(self.root / "missing.json"),
                    str(EXAMPLES / "mn.json"),
                    "--locale",
                    "mn",
                ]
            )
        self.assertEqual((clean, findings, invalid), (0, 1, 2))


if __name__ == "__main__":
    unittest.main()
