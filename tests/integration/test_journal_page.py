"""Integration tests: the Research Journal page runs and saves records."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from siren.database.connection import connect
from siren.database.initialize import initialize_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]
JOURNAL = str(PROJECT_ROOT / "views" / "08_Research_Journal.py")

pytestmark = pytest.mark.integration


def test_journal_shows_starter_roadmap_as_open_work(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(JOURNAL, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "planned, not yet implemented" not in " ".join(i.value for i in at.info)

    connection = connect(isolated_env)
    try:
        open_count = connection.execute(
            "SELECT COUNT(*) FROM research_tasks WHERE status NOT IN ('done', 'cancelled')"
        ).fetchone()[0]
        done_count = connection.execute(
            "SELECT COUNT(*) FROM research_tasks WHERE status = 'done'"
        ).fetchone()[0]
    finally:
        connection.close()
    assert open_count >= 1
    assert done_count == 0


def test_journal_adds_a_note(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(JOURNAL, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]

    at.text_input(key="note_add_title").set_value("Integration test note")
    at.button(key="note_add_submit").click().run()
    assert not at.exception, [e.value for e in at.exception]

    connection = connect(isolated_env)
    try:
        row = connection.execute(
            "SELECT note_type FROM research_notes WHERE title = 'Integration test note'"
        ).fetchone()
    finally:
        connection.close()
    assert row is not None
    assert row["note_type"] == "daily_note"
