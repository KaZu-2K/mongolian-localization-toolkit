# Installation

## PyPI

```powershell
py -m pip install mongolian-localization-toolkit
mnloc --help
```

Use an isolated environment for project tooling:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install mongolian-localization-toolkit
```

Linux/macOS:

```console
python3 -m venv .venv
. .venv/bin/activate
python -m pip install mongolian-localization-toolkit
```

## Source checkout

```powershell
py -m pip install -e ".[dev]"
py -m unittest discover -s tests -v
```

The release is pure Python and has no runtime dependencies. Development extras pin the linter and package-check tools used by CI.

