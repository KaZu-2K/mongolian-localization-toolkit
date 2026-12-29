# Installation

Python 3.11 or newer is required. The release is pure Python and has no runtime dependencies. PyPI publication is pending; the v0.1.1 wheel is available from the GitHub release.

## Verified v0.1.1 wheel

PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.1/mongolian_localization_toolkit-0.1.1-py3-none-any.whl#sha256=83f5d381adb75f81326e86186fd1929508bbcf2957eb1264a85392458c8ef75f"
.\.venv\Scripts\mnloc.exe --help
```

Linux/macOS:

```console
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.1/mongolian_localization_toolkit-0.1.1-py3-none-any.whl#sha256=83f5d381adb75f81326e86186fd1929508bbcf2957eb1264a85392458c8ef75f"
mnloc --help
```

## Source checkout

```powershell
py -3.11 -m pip install -e ".[dev]"
py -3.11 -m unittest discover -s tests -v
```

Development extras pin the linter and package-check tools used by CI.

