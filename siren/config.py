"""Application configuration and file locations.

All paths are resolved relative to the project root so the app behaves the
same no matter which folder you start it from.

Environment variables (optional):
    SIREN_DB_PATH  Use a different SQLite file (for example, a test database).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from siren import __version__

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH: Path = PROJECT_ROOT / "data" / "local" / "siren.sqlite3"
ASSETS_DIR: Path = PROJECT_ROOT / "assets"
EXPORT_DIR: Path = PROJECT_ROOT / "exports"

# Upload limits used by SIREN Identity (Phase 4). Defined here so every module shares them.
MAX_UPLOAD_BYTES: int = 25 * 1024 * 1024


@dataclass(frozen=True)
class AppConfig:
    """Resolved runtime configuration."""

    version: str
    db_path: Path

    @property
    def db_is_default_location(self) -> bool:
        return self.db_path == DEFAULT_DB_PATH


def load_config() -> AppConfig:
    """Read configuration from the environment, falling back to safe local defaults."""
    override = os.environ.get("SIREN_DB_PATH", "").strip()
    db_path = Path(override).expanduser().resolve() if override else DEFAULT_DB_PATH
    return AppConfig(version=__version__, db_path=db_path)
