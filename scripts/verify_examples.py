from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*arguments: str, expected: int) -> dict[str, object]:
    result = subprocess.run(
        [sys.executable, "-m", "mnloc.cli", *arguments],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != expected:
        raise SystemExit(
            f"example returned {result.returncode}, expected {expected}: "
            f"{' '.join(arguments)}\n{result.stderr}{result.stdout}"
        )
    if "--format" in arguments:
        return json.loads(result.stdout)
    return {"stdout": result.stdout}


def main() -> int:
    source = "examples/source.json"
    clean = run(
        "validate", source, "examples/mn.json", "--locale", "mn", "--format", "json", expected=0
    )
    broken = run(
        "validate",
        source,
        "examples/broken-mn.json",
        "--locale",
        "mn",
        "--format",
        "json",
        expected=1,
    )
    if clean["errors"] != 0:
        raise SystemExit("clean JSON example unexpectedly has errors")
    findings = broken["issues"]
    if not any(
        item["key"] == "welcome" and item["code"] == "placeholder_mismatch" for item in findings
    ):
        raise SystemExit("broken JSON example did not identify the missing welcome placeholder")

    coverage = run(
        "coverage", source, "examples/mn.json", "--locale", "mn", "--format", "json", expected=0
    )
    if coverage["translated"] != 4 or coverage["percent"] != 100.0:
        raise SystemExit("JSON coverage example returned unexpected values")
    comparison = run(
        "compare",
        "examples/mn.json",
        "examples/broken-mn.json",
        "--locale",
        "mn",
        "--format",
        "json",
        expected=0,
    )
    if comparison["changed"] != ["welcome"]:
        raise SystemExit("JSON comparison example did not identify welcome")
    review = run(
        "review",
        "examples/source-review.json",
        "examples/mn-review.json",
        "--locale",
        "mn",
        "--format",
        "json",
        expected=0,
    )
    if review["review_required"] != 1 or review["flags"][0]["key"] != "location.title":
        raise SystemExit("contextual review example did not preserve the flagged key")
    profile = run("profile", "zh", "--format", "json", expected=0)
    if profile["script"] != "Simplified Chinese":
        raise SystemExit("Chinese structural profile does not document the tested script")

    csv_clean = run(
        "validate",
        "examples/godot-source.csv",
        "examples/godot-mn.csv",
        "--locale",
        "mn",
        "--source-locale",
        "en",
        "--format",
        "json",
        expected=0,
    )
    csv_broken = run(
        "validate",
        "examples/godot-source.csv",
        "examples/godot-broken-mn.csv",
        "--locale",
        "mn",
        "--source-locale",
        "en",
        "--format",
        "json",
        expected=1,
    )
    if csv_clean["errors"] != 0 or not any(
        item["code"] == "placeholder_mismatch" for item in csv_broken["issues"]
    ):
        raise SystemExit("Godot-style CSV example contract failed")
    godot_table = run(
        "validate",
        "examples/godot-table.csv",
        "examples/godot-table.csv",
        "--locale",
        "mn",
        "--source-locale",
        "en",
        "--format",
        "json",
        expected=0,
    )
    if godot_table["errors"] != 0:
        raise SystemExit("single-file Godot locale-column CSV example is not clean")
    godot_broken = run(
        "validate",
        "examples/godot-broken-table.csv",
        "examples/godot-broken-table.csv",
        "--locale",
        "mn",
        "--source-locale",
        "en",
        "--format",
        "json",
        expected=1,
    )
    if not any(item["code"] == "placeholder_mismatch" for item in godot_broken["issues"]):
        raise SystemExit("single-file Godot broken sample did not report its placeholder")
    print("Examples verified: JSON clean/broken and locale-column CSV clean/broken.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
