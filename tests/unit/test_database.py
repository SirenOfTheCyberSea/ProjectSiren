"""Database initialization, schema, constraints, and seed behaviour."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from siren.database.connection import connect
from siren.database.initialize import get_schema_version, initialize_database
from siren.database.schema import MIGRATIONS, SCHEMA_VERSION, TABLES

EXPECTED_TABLES = {
    "app_settings",
    "research_projects",
    "research_publications",
    "psychological_theories",
    "publication_theory_links",
    "threat_cases",
    "attack_techniques",
    "case_technique_links",
    "study_protocols",
    "dataset_registry",
    "synthetic_records",
    "analysis_runs",
    "evidence_reports",
    "defensive_controls",
    "research_notes",
    "research_tasks",
    "reports",
    "schema_versions",
}


def _table_names(path: Path) -> set[str]:
    connection = connect(path)
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
        return {row["name"] for row in rows}
    finally:
        connection.close()


def test_initialization_creates_every_planned_table(db_path: Path) -> None:
    assert EXPECTED_TABLES <= _table_names(db_path)


def test_schema_version_is_recorded(db_path: Path) -> None:
    assert get_schema_version(db_path) == SCHEMA_VERSION
    assert SCHEMA_VERSION == MIGRATIONS[-1][0]


def test_initialization_is_repeatable_and_applies_no_migration_twice(db_path: Path) -> None:
    summary = initialize_database(db_path)
    assert summary["migrations_applied"] == 0
    assert summary["schema_version"] == SCHEMA_VERSION
    connection = connect(db_path)
    try:
        count = connection.execute("SELECT COUNT(*) FROM schema_versions").fetchone()[0]
        projects = connection.execute("SELECT COUNT(*) FROM research_projects").fetchone()[0]
    finally:
        connection.close()
    assert count == len(MIGRATIONS)
    assert projects == 5  # seeding does not duplicate rows


def test_reinitialization_does_not_overwrite_researcher_edits(db_path: Path) -> None:
    connection = connect(db_path)
    try:
        connection.execute(
            "UPDATE research_projects SET title = 'My edited title' WHERE project_code = 'SIREN-001'"
        )
        connection.commit()
    finally:
        connection.close()

    initialize_database(db_path)

    connection = connect(db_path)
    try:
        title = connection.execute(
            "SELECT title FROM research_projects WHERE project_code = 'SIREN-001'"
        ).fetchone()[0]
    finally:
        connection.close()
    assert title == "My edited title"


def test_five_proposed_projects_are_seeded_and_labeled(db_path: Path) -> None:
    connection = connect(db_path)
    try:
        rows = connection.execute(
            "SELECT project_code, title, status, label FROM research_projects ORDER BY project_code"
        ).fetchall()
    finally:
        connection.close()
    assert [row["project_code"] for row in rows] == [f"SIREN-00{i}" for i in range(1, 6)]
    assert rows[0]["title"] == "The Hacker's Paradox"
    assert all(row["status"] == "proposed" for row in rows)
    assert all("Proposed" in row["label"] for row in rows)


def test_starter_content_is_limited_to_references_theories_and_placeholders(db_path: Path) -> None:
    """The starter database must not invent incident evidence, protocols, or datasets."""
    connection = connect(db_path)
    try:
        assert connection.execute("SELECT COUNT(*) FROM research_publications").fetchone()[0] == 7
        assert connection.execute("SELECT COUNT(*) FROM psychological_theories").fetchone()[0] == 17
        real_cases = connection.execute(
            "SELECT COUNT(*) FROM threat_cases WHERE case_code NOT LIKE 'PH-%'"
        ).fetchone()[0]
        assert real_cases == 0
        for table in ("study_protocols", "dataset_registry"):
            assert connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
        unverified = connection.execute(
            "SELECT COUNT(*) FROM research_publications WHERE verification_status != 'requires_verification'"
        ).fetchone()[0]
        assert unverified == 0
    finally:
        connection.close()


def test_foreign_keys_are_enforced(db_path: Path) -> None:
    connection = connect(db_path)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO research_tasks (project_id, title) VALUES (9999, 'orphan task')")
    finally:
        connection.close()


def test_check_constraint_rejects_unknown_status(db_path: Path) -> None:
    connection = connect(db_path)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO research_tasks (title, status) VALUES ('bad', 'finished_maybe')")
    finally:
        connection.close()


def test_duplicate_doi_is_rejected_by_database(db_path: Path) -> None:
    connection = connect(db_path)
    try:
        connection.execute(
            "INSERT INTO research_publications (publication_code, title, doi) "
            "VALUES ('PUB-1', 'First', '10.1000/abc')"
        )
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO research_publications (publication_code, title, doi) "
                "VALUES ('PUB-2', 'Second', '10.1000/abc')"
            )
    finally:
        connection.close()


def test_missing_database_reports_version_zero(tmp_path: Path) -> None:
    assert get_schema_version(tmp_path / "absent.sqlite3") == 0


def test_non_siren_sqlite_file_reports_version_zero(tmp_path: Path) -> None:
    path = tmp_path / "other.sqlite3"
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE unrelated (x INTEGER)")
    connection.commit()
    connection.close()
    assert get_schema_version(path) == 0


def test_table_list_matches_schema_module() -> None:
    assert len(TABLES) >= len(EXPECTED_TABLES) - 1  # schema_versions is created separately
