"""Mask credentials in report and trace folders before they are uploaded.

Usage:  python scripts/mask_outputs.py allure-results test-results
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.masking import mask_directory  # noqa: E402

if __name__ == "__main__":
    for directory in sys.argv[1:]:
        mask_directory(directory)
        print(f"Masked: {directory}")
