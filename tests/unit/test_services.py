"""Metrics, settings, project selection, and health checks (business logic, no UI)."""

from __future__ import annotations

from pathlib import Path

import pytest

from siren.database.connection import connect
from siren.services.health import check_database, run_all_checks
from siren.services.metrics import collect_command_center_metrics
from siren.services.projects import get_project, list_projects
from siren.services.settings import (
    get_active_project_code,
    get_setting,
    set_active_project_code,
    set_setting,
    set_theme,
)
from siren.validation.validators import ValidationError


def _execute(path: Path, sql: str, params: tuple = ()) -> None:
    connection = connect(path)
    try:
        connection.execute(sql, params)
        connection.commit()
    finally:
        connection.close()


# --- Metrics --------------------------------------------------------------------


def test_metrics_are_zero_on_fresh_database(blank_db: Path) -> None:
    metrics = collect_command_center_metrics(blank_db)
    assert metrics.publications == 0
    assert metrics.threat_cases == 0
    assert metrics.synthetic_datasets == 0
    assert metrics.imported_datasets == 0
    assert metrics.completion_percent == 0.0
    assert metrics.protocols_by_ethics_status == {}


def test_metrics_reflect_inserted_rows(blank_db: Path) -> None:
    _execute(blank_db, "INSERT INTO research_publications (publication_code, title) VALUES ('PUB-1', 'A')")
    _execute(blank_db, "INSERT INTO research_publications (publication_code, title) VALUES ('PUB-2', 'B')")
    _execute(blank_db, "INSERT INTO threat_cases (case_code, case_name) VALUES ('CASE-1', 'C')")
    _execute(
        blank_db,
        "INSERT INTO dataset_registry (dataset_code, name, data_class, is_simulation) "
        "VALUES ('DS-SYN', 'Synthetic demo', 'synthetic', 1)",
    )
    _execute(
        blank_db,
        "INSERT INTO dataset_registry (dataset_code, name, data_class) "
        "VALUES ('DS-PUB', 'Public set', 'public_research')",
    )
    _execute(blank_db, "INSERT INTO research_tasks (title, status) VALUES ('t1', 'done')")
    _execute(blank_db, "INSERT INTO research_tasks (title, status) VALUES ('t2', 'todo')")
    _execute(blank_db, "INSERT INTO research_tasks (title, status) VALUES ('t3', 'done')")
    _execute(blank_db, "INSERT INTO research_tasks (title, status) VALUES ('t4', 'todo')")

    metrics = collect_command_center_metrics(blank_db)
    assert metrics.publications == 2
    assert metrics.threat_cases == 1
    assert metrics.synthetic_datasets == 1
    assert metrics.imported_datasets == 1  # synthetic and imported are counted separately
    assert metrics.tasks_total == 4
    assert metrics.tasks_completed == 2
    assert metrics.completion_percent == 50.0


def test_protocol_ethics_breakdown(db_path: Path) -> None:
    protocols = [
        ("S-1", "not_started"),
        ("S-2", "not_started"),
        ("S-3", "approved_by_external_ethics_body"),
    ]
    for code, status in protocols:
        _execute(
            db_path,
            "INSERT INTO study_protocols (study_code, title, ethics_review_status) VALUES (?, 'x', ?)",
            (code, status),
        )
    metrics = collect_command_center_metrics(db_path)
    assert metrics.protocols == 3
    assert metrics.protocols_by_ethics_status == {
        "approved_by_external_ethics_body": 1,
        "not_started": 2,
    }


# --- Settings and projects -----------------------------------------------------


def test_setting_round_trip(db_path: Path) -> None:
    assert get_setting(db_path, "researcher_name") == ""
    set_setting(db_path, "researcher_name", "Test Researcher")
    assert get_setting(db_path, "researcher_name") == "Test Researcher"
    set_setting(db_path, "researcher_name", "Updated")
    assert get_setting(db_path, "researcher_name") == "Updated"


def test_setting_key_validation(db_path: Path) -> None:
    with pytest.raises(ValidationError):
        set_setting(db_path, "", "value")
    with pytest.raises(ValidationError):
        set_setting(db_path, "k" * 65, "value")


def test_default_active_project_and_selection(db_path: Path) -> None:
    assert get_active_project_code(db_path) == "SIREN-001"
    assert set_active_project_code(db_path, "siren-003") == "SIREN-003"
    assert get_active_project_code(db_path) == "SIREN-003"


def test_unknown_project_cannot_be_selected(db_path: Path) -> None:
    with pytest.raises(ValidationError, match="No research project"):
        set_active_project_code(db_path, "SIREN-999")
    assert get_active_project_code(db_path) == "SIREN-001"


def test_theme_must_be_dark_or_light(db_path: Path) -> None:
    assert set_theme(db_path, "light") == "light"
    with pytest.raises(ValidationError):
        set_theme(db_path, "neon")


def test_projects_listed_in_order(db_path: Path) -> None:
    projects = list_projects(db_path)
    assert [p.project_code for p in projects] == [f"SIREN-00{i}" for i in range(1, 6)]
    assert get_project(db_path, "SIREN-004").title == "Emotional Privilege Escalation"
    assert get_project(db_path, "SIREN-404") is None


# --- Health checks ----------------------------------------------------------------


def test_health_reports_missing_database(tmp_path: Path) -> None:
    checks = check_database(tmp_path / "none.sqlite3")
    assert len(checks) == 1 and checks[0].passed is False


def test_health_passes_for_initialized_database(db_path: Path) -> None:
    checks = {c.name: c for c in check_database(db_path)}
    assert checks["Database file"].passed
    assert checks["Schema version"].passed
    assert checks["SQLite integrity (quick_check)"].passed
    assert checks["Foreign keys enforced"].passed


def test_optional_tools_are_reported_but_never_required(db_path: Path) -> None:
    optional = [c for c in run_all_checks(db_path) if c.name in {"exiftool", "c2patool"}]
    assert len(optional) == 2
    assert all(c.required is False for c in optional)
    # Not installed is shown as optional, never as a pass or a failure.
    for check in optional:
        if not check.passed:
            assert check.status_label == "Optional (not installed)"
