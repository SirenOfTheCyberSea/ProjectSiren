"""The PH-001 placeholder is no longer seeded, and it is removed from existing databases only if untouched."""

from __future__ import annotations

from pathlib import Path

from siren.database.connection import connect, transaction
from siren.database.initialize import initialize_database
from siren.database.seed import PLACEHOLDER_SUMMARY


def _case_codes(path: Path) -> list[str]:
    connection = connect(path)
    try:
        return [row[0] for row in connection.execute("SELECT case_code FROM threat_cases").fetchall()]
    finally:
        connection.close()


def _simulate_old_database(path: Path, summary: str) -> None:
    """Re-create the PH-001 record an earlier version seeded, and clear the removal flag."""
    with transaction(path) as connection:
        connection.execute(
            "INSERT INTO threat_cases (case_code, case_name, incident_category, public_summary, "
            "verification_status) VALUES ('PH-001', 'Mia Ash (placeholder)', "
            "'Relationship-related information exposure', ?, 'requires_verification')",
            (summary,),
        )
        connection.execute("DELETE FROM app_settings WHERE key = 'remove_ph001_v1'")


def test_new_database_has_no_mia_ash_placeholder(db_path: Path) -> None:
    codes = _case_codes(db_path)
    assert "PH-001" not in codes
    assert {"PH-002", "PH-003", "PH-004", "PH-005"} <= set(codes)


def test_untouched_ph001_is_removed_from_an_existing_database(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    initialize_database(path)
    _simulate_old_database(path, PLACEHOLDER_SUMMARY)
    assert "PH-001" in _case_codes(path)

    initialize_database(path)
    assert "PH-001" not in _case_codes(path)


def test_edited_ph001_is_kept_for_the_researcher_to_decide(tmp_path: Path) -> None:
    path = tmp_path / "edited.sqlite3"
    initialize_database(path)
    _simulate_old_database(path, "The researcher wrote their own summary here.")

    initialize_database(path)
    assert "PH-001" in _case_codes(path)
