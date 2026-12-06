"""Keeps the credentials generated during a run out of tracebacks, logs, reports and traces.

Only the standard library is used, so CI can run the masking even if the tests were cut short.
"""
import re
import zipfile
from pathlib import Path

MASK = "***"
TEXT_SUFFIXES = {".json", ".txt", ".log", ".xml", ".html", ".md", ".csv", ".properties"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webm"}

_PATTERNS = (
    # Passwords made by data_factory.strong_password, also when cut short.
    (re.compile(rb"Aa1![A-Za-z0-9_\-]{3,}"), MASK.encode()),
    # JSON Web Tokens, also when cut short.
    (re.compile(rb"eyJ[A-Za-z0-9_\-]{10,}(?:\.[A-Za-z0-9_\-]*){0,2}"), MASK.encode()),
    # Any other bearer token.
    (re.compile(rb"(Bearer )(?!\*)[A-Za-z0-9._~+/=\-]{8,}"), rb"\1" + MASK.encode()),
)


class Secret(str):
    """A string that works normally but never shows its value in a repr."""

    def __repr__(self) -> str:
        return repr(MASK)


def mask_bytes(data: bytes) -> bytes:
    for pattern, replacement in _PATTERNS:
        data = pattern.sub(replacement, data)
    return data


def mask(text: str) -> str:
    return mask_bytes(text.encode("utf-8", "surrogateescape")).decode("utf-8", "surrogateescape")


def _mask_file(path: Path) -> None:
    data = path.read_bytes()
    masked = mask_bytes(data)
    if masked != data:
        path.write_bytes(masked)


def _mask_zip(path: Path) -> None:
    """Rewrite an archive (a Playwright trace) with every non-image entry masked."""
    temporary = path.with_name(path.name + ".masking")
    try:
        with zipfile.ZipFile(path) as source, zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as target:
            for entry in source.infolist():
                data = source.read(entry)
                if Path(entry.filename).suffix.lower() not in IMAGE_SUFFIXES:
                    data = mask_bytes(data)
                target.writestr(entry.filename, data)
        temporary.replace(path)
    except zipfile.BadZipFile:
        path.unlink()  # cannot be checked, so it must not be published
    finally:
        temporary.unlink(missing_ok=True)


def mask_directory(directory: str | Path) -> None:
    """Mask every report file and trace under `directory`. Safe to run more than once."""
    for path in Path(directory).rglob("*"):
        if not path.is_file():
            continue
        if path.suffix == ".zip":
            _mask_zip(path)
        elif path.suffix.lower() in TEXT_SUFFIXES:
            _mask_file(path)
