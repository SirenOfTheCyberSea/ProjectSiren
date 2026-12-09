"""Safe file handling helpers.

Used by every module that writes or reads files: exports, backups, and uploads.

* ``safe_filename`` strips characters that could cause path tricks.
* ``ensure_within`` blocks path traversal (``../../etc/passwd``).
* ``sanitize_csv_cell`` neutralizes spreadsheet formula injection in CSV exports.
* ``sha256_bytes`` / ``sha512_bytes`` compute hashes for evidence integrity checks.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

_UNSAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")
_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


class UnsafePathError(ValueError):
    """Raised when a path would escape the folder it must stay inside."""


def safe_filename(name: str, default: str = "export", max_length: int = 120) -> str:
    """Turn arbitrary text into a safe, portable file name.

    Only letters, digits, dot, underscore and hyphen are kept. Leading dots are removed
    so the result can never be a hidden file or ``..``.
    """
    stem = _UNSAFE_CHARS.sub("_", (name or "").strip()).strip("._")
    if not stem:
        stem = default
    return stem[:max_length]


def ensure_within(base_dir: Path, candidate: Path) -> Path:
    """Resolve ``candidate`` and confirm it lies inside ``base_dir``.

    Raises ``UnsafePathError`` on traversal attempts, including symlinks that point outside.
    """
    base = base_dir.resolve()
    resolved = candidate.resolve()
    if resolved != base and base not in resolved.parents:
        raise UnsafePathError(f"Refusing to use a path outside the allowed folder: {candidate.name}")
    return resolved


def sanitize_csv_cell(value: object) -> object:
    """Prefix risky text so spreadsheet apps show it as text, not as a formula.

    Values starting with ``= + - @`` (or a tab/carriage return) get a leading apostrophe.
    Numbers are returned unchanged so negative numbers in data still work.
    """
    if isinstance(value, str) and value.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


def sha256_bytes(data: bytes) -> str:
    """Return the lowercase hex SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def sha512_bytes(data: bytes) -> str:
    """Return the lowercase hex SHA-512 digest of ``data``."""
    return hashlib.sha512(data).hexdigest()
