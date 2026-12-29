# Synthetic benchmark

The benchmark measures one operation: reading two temporary UTF-8 JSON catalogs and running the structural validator. It does not measure translation quality, model inference, file extraction, disk packaging, or end-to-end game localization.

Reproduce with `python scripts/benchmark.py --seed 20261229 --repetitions 5 --sizes 1000 10000 100000`. Each generated row is synthetic and includes one named placeholder. The script reports Python version, platform/processor string, fixed seed, per-size median wall time, median `tracemalloc` peak, and errors per repetition. Results vary by machine and should not be compared without matching environments.

## Local synthetic run

Executed with Python 3.11.9 on Windows, seed `20261229`, five repetitions per size. Every run reported zero validation errors.

| Synthetic rows | Median runtime | Median peak traced memory |
| ---: | ---: | ---: |
| 1,000 | 0.148 s | 0.49 MiB |
| 10,000 | 1.495 s | 5.31 MiB |
| 100,000 | 14.195 s | 59.37 MiB |

This measures local JSON loading plus structural validation only. It is not a translation throughput or quality result, and it is not a cross-machine comparison.

