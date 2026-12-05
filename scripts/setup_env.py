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


def main() -> None:
    if not VENV.exists():
        venv.create(VENV, with_pip=True)
    python = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    for command in (
        ["-m", "pip", "install", "-r", str(ROOT / "requirements.txt")],
        ["-m", "playwright", "install", "chromium"],
    ):
        subprocess.run([str(python), *command], check=True, cwd=ROOT)
    activate = r".venv\Scripts\activate" if os.name == "nt" else "source .venv/bin/activate"
    print(f"\nReady. Activate with '{activate}' and run 'pytest -m sanity'.")


if __name__ == "__main__":
    sys.exit(main())
