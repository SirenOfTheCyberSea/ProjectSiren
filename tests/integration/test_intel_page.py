"""Integration tests: the SIREN Intel page runs, shows placeholders honestly, and saves a case."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from siren.database.connection import connect
from siren.database.initialize import initialize_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTEL = str(PROJECT_ROOT / "views" / "02_Intel.py")

pytestmark = pytest.mark.integration


def test_intel_page_shows_placeholders_as_placeholders(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(INTEL, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "planned, not yet implemented" not in " ".join(i.value for i in at.info)
    assert "Documented cases" in [m.label for m in at.metric]
    documented = next(m for m in at.metric if m.label == "Documented cases")
    assert documented.value == "0"


def test_intel_page_adds_a_case(isolated_env: Path) -> None:
    initialize_database(isolated_env)
    at = AppTest.from_file(INTEL, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]

    at.text_input(key="case_add_name").set_value("Integration test case")
    at.button(key="case_add_submit").click().run()
    assert not at.exception, [e.value for e in at.exception]

    connection = connect(isolated_env)
    try:
        row = connection.execute(
            "SELECT case_code, verification_status FROM threat_cases "
            "WHERE case_name = 'Integration test case'"
        ).fetchone()
    finally:
        connection.close()
    assert row is not None
    assert row["case_code"].startswith("INTEL-")
    assert row["verification_status"] == "requires_verification"
