from __future__ import annotations

import argparse
import json
import platform
import random
import statistics
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

from mnloc import __version__
from mnloc.core import load_catalog, validate


def benchmark(size: int, repetitions: int, seed: int) -> dict[str, object]:
    rng = random.Random(seed)
    with tempfile.TemporaryDirectory(prefix="mnloc-bench-") as folder:
        root = Path(folder)
        source_path, target_path = root / "source.json", root / "target.json"
        source = {
            f"item.{index:06d}": f"Item {index}: {{name}} ({rng.randrange(1000)})"
            for index in range(size)
        }
        target = {
            key: f"Монгол мөр {index}: {{name}} ({source[key].rsplit('(', 1)[-1]}"
            for index, key in enumerate(source)
        }
        source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
        target_path.write_text(json.dumps(target, ensure_ascii=False), encoding="utf-8")
        durations: list[float] = []
        peaks: list[int] = []
        errors: list[int] = []
        for _ in range(repetitions):
            tracemalloc.start()
            started = time.perf_counter()
            left = load_catalog(source_path, "mn", "source")
            right = load_catalog(target_path, "mn", "target")
            report = validate(left, right, "mn")
            durations.append(time.perf_counter() - started)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peaks.append(peak)
            errors.append(report["errors"])
        return {
            "records": size,
            "repetitions": repetitions,
            "seed": seed,
            "median_seconds": round(statistics.median(durations), 6),
            "median_peak_mib": round(statistics.median(peaks) / (1024 * 1024), 2),
            "errors_each_run": errors,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark synthetic mnloc validation catalogs.")
    parser.add_argument("--seed", type=int, default=20261229)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 10_000, 100_000])
    args = parser.parse_args()
    if args.repetitions < 1 or any(size < 0 for size in args.sizes):
        parser.error("repetitions must be positive and sizes cannot be negative")
    report = {
        "tool_version": __version__,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "operation": "JSON source/target load and structural validation using tracemalloc",
        "environment": {"cpu": platform.processor() or "not reported"},
        "results": [benchmark(size, args.repetitions, args.seed) for size in args.sizes],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
