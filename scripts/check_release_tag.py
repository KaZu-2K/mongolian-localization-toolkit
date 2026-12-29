from __future__ import annotations

import os
import tomllib
from pathlib import Path


def main() -> int:
    tag = os.environ.get("RELEASE_TAG", "")
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    expected = f"v{project['project']['version']}"
    if tag != expected:
        raise SystemExit(f"release tag {tag!r} does not match project version {expected!r}")
    print(f"Verified release tag {tag}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
