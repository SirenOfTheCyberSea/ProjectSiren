"""Integration tests: run the real Streamlit app against a temporary database."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from siren.database.connection import connect
from siren.database.initialize import initialize_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP = str(PROJECT_ROOT / "app.py")

pytestmark = pytest.mark.integration


def _run(isolated_env: Path) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    return at


def test_app_launches_without_exceptions(isolated_env: Path) -> None:
    at = _run(isolated_env)
    assert not at.exception, [e.value for e in at.exception]
    assert isolated_env.exists(), "the app should create the database on first run"


def test_command_center_shows_database_derived_metrics(isolated_env: Path) -> None:
    at = _run(isolated_env)
    rendered = " ".join(m.value for m in at.markdown)
    # The paper count shown must equal the number of rows in the database, not an invented number.
    connection = connect(isolated_env)
    try:
        expected = connection.execute("SELECT COUNT(*) FROM research_publications").fetchone()[0]
    finally:
        connection.close()
    assert re.search(
        rf'class="label">Academic papers cataloged</div><div class="value">{expected}</div>', rendered
    )
    assert "Research task completion" in rendered


def test_active_project_selection_persists_across_runs(isolated_env: Path) -> None:
    at = _run(isolated_env)
    at.selectbox[0].select("SIREN-002").run()
    assert not at.exception
    connection = connect(isolated_env)
    try:
        value = connection.execute(
            "SELECT value FROM app_settings WHERE key = 'active_project_code'"
        ).fetchone()[0]
    finally:
        connection.close()
    assert value == "SIREN-002"


def test_settings_page_runs_and_shows_health_checks(isolated_env: Path) -> None:
    initialize_database(isolated_env)  # app.py normally does this; the page is run on its own here
    at = AppTest.from_file(str(PROJECT_ROOT / "views" / "09_Settings.py"), default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    checks_table = at.table[0].value
    assert "Schema version" in set(checks_table["Check"])
    assert "Database file" in set(checks_table["Check"])


def test_planned_module_pages_are_honest_about_status(isolated_env: Path) -> None:
    """Every module page that is not built yet must say so, never show fake results."""
    for page in (
        "02_Intel.py",
        "03_Lab.py",
        "04_Identity.py",
        "05_Analytics.py",
        "06_Shield.py",
        "07_Reports.py",
        "08_Research_Journal.py",
    ):
        at = AppTest.from_file(str(PROJECT_ROOT / "views" / page), default_timeout=60)
        at.run()
        assert not at.exception, f"{page} raised an exception"
        info_texts = " ".join(i.value for i in at.info)
        assert "planned, not yet implemented" in info_texts, page


def test_mind_page_adds_and_lists_a_publication(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(str(PROJECT_ROOT / "views" / "01_Mind.py"), default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "planned, not yet implemented" not in " ".join(i.value for i in at.info)

    # Add a record through the form on the Add tab.
    at.text_input(key="add_title").set_value("Integration test source")
    at.text_input(key="add_doi").set_value("10.1000/integration-1")
    at.button(key="add_submit").click().run()
    assert not at.exception

    connection = connect(isolated_env)
    try:
        row = connection.execute(
            "SELECT publication_code, title, verification_status FROM research_publications "
            "WHERE title = 'Integration test source'"
        ).fetchone()
    finally:
        connection.close()
    assert row is not None
    assert row["title"] == "Integration test source"
    assert row["verification_status"] == "requires_verification"
