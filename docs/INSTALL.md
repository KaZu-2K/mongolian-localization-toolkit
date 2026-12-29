# Installation

Python 3.11 or newer is required. The release is pure Python and has no runtime dependencies. PyPI publication is pending; the v0.1.0 wheel is available from the GitHub release.

## Verified v0.1.0 wheel

PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.0/mongolian_localization_toolkit-0.1.0-py3-none-any.whl#sha256=4d3bed8ebff96a36aed7989907d13d27ad5c4d2a9247b14e34f38d20cc04a537"
.\.venv\Scripts\mnloc.exe --help
```

Linux/macOS:

```console
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.0/mongolian_localization_toolkit-0.1.0-py3-none-any.whl#sha256=4d3bed8ebff96a36aed7989907d13d27ad5c4d2a9247b14e34f38d20cc04a537"
mnloc --help
```

## Source checkout

```powershell
py -3.11 -m pip install -e ".[dev]"
py -3.11 -m unittest discover -s tests -v
```

Development extras pin the linter and package-check tools used by CI.

