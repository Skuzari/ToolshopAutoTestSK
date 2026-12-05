"""One-command local setup: virtual environment, dependencies and the Chromium browser.

Usage (from the repository root):  python scripts/setup_env.py
"""
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
MIN_PYTHON = (3, 10)
VERSION_CHECK = f"import sys; sys.exit(sys.version_info < {MIN_PYTHON})"


def main() -> None:
    if sys.version_info < MIN_PYTHON:
        sys.exit(f"Python 3.10 or newer is required, this is {sys.version.split()[0]}.")
    if not VENV.exists():
        venv.create(VENV, with_pip=True)
    python = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if subprocess.run([str(python), "-c", VERSION_CHECK]).returncode:
        sys.exit(f"{VENV} was created with an older Python. Delete that folder and run this script again.")
    for command in (
        ["-m", "pip", "install", "-r", str(ROOT / "requirements.txt")],
        ["-m", "playwright", "install", "chromium"],
    ):
        subprocess.run([str(python), *command], check=True, cwd=ROOT)
    activate = r".venv\Scripts\activate" if os.name == "nt" else "source .venv/bin/activate"
    print(f"\nReady. Activate with '{activate}' and run 'pytest -m sanity'.")


if __name__ == "__main__":
    sys.exit(main())
