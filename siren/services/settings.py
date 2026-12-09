"""Read and write application settings and the active research project.

Settings live in the ``app_settings`` table. Values are always stored as text.
"""

from __future__ import annotations

from pathlib import Path

from siren.database.connection import connect, transaction
from siren.validation.validators import ValidationError, validate_code

ALLOWED_THEMES: tuple[str, ...] = ("dark", "light")


def get_setting(db_path: Path | str, key: str, default: str = "") -> str:
    """Return a setting value, or ``default`` when it is not set."""
    connection = connect(db_path)
    try:
        row = connection.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row is not None else default
    finally:
        connection.close()


def set_setting(db_path: Path | str, key: str, value: str) -> None:
    """Create or update one setting."""
    if not key or len(key) > 64:
        raise ValidationError("Setting names must be 1 to 64 characters.")
    with transaction(db_path) as connection:
        connection.execute(
            "INSERT INTO app_settings (key, value, updated_at) "
            "VALUES (?, ?, strftime('%Y-%m-%dT%H:%M:%fZ', 'now')) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value, "
            "updated_at = excluded.updated_at",
            (key, value),
        )


def get_active_project_code(db_path: Path | str) -> str:
    """Return the code of the research project the researcher selected."""
    return get_setting(db_path, "active_project_code", "SIREN-001")


def set_active_project_code(db_path: Path | str, code: str) -> str:
    """Select an existing research project as active. Returns the stored code."""
    clean = validate_code(code, "Project code")
    connection = connect(db_path)
    try:
        exists = connection.execute(
            "SELECT 1 FROM research_projects WHERE project_code = ?", (clean,)
        ).fetchone()
    finally:
        connection.close()
    if exists is None:
        raise ValidationError(f"No research project with code {clean} exists.")
    set_setting(db_path, "active_project_code", clean)
    return clean


def set_theme(db_path: Path | str, theme: str) -> str:
    """Store the theme preference ('dark' or 'light')."""
    if theme not in ALLOWED_THEMES:
        raise ValidationError("Theme must be 'dark' or 'light'.")
    set_setting(db_path, "theme", theme)
    return theme
