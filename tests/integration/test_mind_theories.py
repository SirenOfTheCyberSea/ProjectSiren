"""Integration test: the Theories tab on the Mind page saves a theory to the database."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from siren.database.connection import connect
from siren.database.initialize import initialize_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MIND = str(PROJECT_ROOT / "views" / "01_Mind.py")

pytestmark = pytest.mark.integration


def test_mind_theories_tab_adds_a_theory(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(MIND, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]

    at.text_input(key="theory_add_name").set_value("Integration test theory")
    at.button(key="theory_add_submit").click().run()
    assert not at.exception, [e.value for e in at.exception]

    connection = connect(isolated_env)
    try:
        row = connection.execute(
            "SELECT theory_code, theory_status, verification_status FROM psychological_theories "
            "WHERE name = 'Integration test theory'"
        ).fetchone()
    finally:
        connection.close()
    assert row is not None
    assert row["theory_status"] == "proposed_hypothesis"
    assert row["verification_status"] == "requires_verification"
