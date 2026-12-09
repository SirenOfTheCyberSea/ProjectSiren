"""Application health checks and dependency status.

Used by the Settings page and by ``scripts/run_health_check.py``.
Checks report what they observe. Missing optional tools are reported as
"not installed", never as a successful verification.
"""

from __future__ import annotations

import shutil
import sys
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

from siren.database.connection import connect
from siren.database.initialize import get_schema_version
from siren.database.schema import SCHEMA_VERSION

REQUIRED_PACKAGES: tuple[str, ...] = ("streamlit", "pandas", "plotly")
OPTIONAL_TOOLS: dict[str, str] = {
    "exiftool": "Richer metadata extraction (Phase 4, optional)",
    "c2patool": "C2PA provenance inspection (Phase 4, optional)",
}


@dataclass(frozen=True)
class HealthCheck:
    name: str
    passed: bool
    detail: str
    required: bool = True  # optional checks are reported as "Optional", never as failures

    @property
    def status_label(self) -> str:
        if self.passed:
            return "Pass"
        return "Attention" if self.required else "Optional (not installed)"


def check_database(db_path: Path) -> list[HealthCheck]:
    """Confirm the database exists, is readable, and is at the expected schema version."""
    checks: list[HealthCheck] = []
    if not db_path.exists():
        return [HealthCheck("Database file", False, "Not created yet. Run the initializer.")]
    checks.append(HealthCheck("Database file", True, "Found"))

    version = get_schema_version(db_path)
    checks.append(
        HealthCheck(
            "Schema version",
            version == SCHEMA_VERSION,
            f"Installed {version}, expected {SCHEMA_VERSION}",
        )
    )
    connection = connect(db_path)
    try:
        result = connection.execute("PRAGMA quick_check").fetchone()[0]
        checks.append(HealthCheck("SQLite integrity (quick_check)", result == "ok", str(result)))
        foreign_keys = connection.execute("PRAGMA foreign_keys").fetchone()[0]
        state = "ON" if foreign_keys else "OFF"
        checks.append(HealthCheck("Foreign keys enforced", bool(foreign_keys), state))
    finally:
        connection.close()
    return checks


def check_dependencies() -> list[HealthCheck]:
    """Report the Python version and the installed version of each required package."""
    checks = [
        HealthCheck(
            "Python version",
            (3, 11) <= sys.version_info[:2] < (3, 13),
            f"{sys.version.split()[0]} (supported: 3.11 or 3.12)",
        )
    ]
    for package in REQUIRED_PACKAGES:
        try:
            checks.append(HealthCheck(package, True, metadata.version(package)))
        except metadata.PackageNotFoundError:
            checks.append(HealthCheck(package, False, "Not installed. See docs/installation.md"))
    return checks


def check_optional_tools() -> list[HealthCheck]:
    """Look for optional command-line tools. Absence is informational, not an error."""
    results: list[HealthCheck] = []
    for tool, purpose in OPTIONAL_TOOLS.items():
        location = shutil.which(tool)
        detail = f"Found at {location}" if location else f"Not installed. {purpose}."
        results.append(HealthCheck(tool, location is not None, detail, required=False))
    return results


def run_all_checks(db_path: Path) -> list[HealthCheck]:
    """Run every check and return them in display order."""
    return [*check_dependencies(), *check_database(db_path), *check_optional_tools()]
