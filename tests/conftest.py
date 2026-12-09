"""Shared pytest fixtures. Every test uses its own temporary database, never the real one."""

from __future__ import annotations

from pathlib import Path

import pytest

from siren.database.connection import transaction
from siren.database.initialize import initialize_database


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    """An initialized SIREN database in a temporary folder, including starter content."""
    path = tmp_path / "test_siren.sqlite3"
    initialize_database(path)
    return path


@pytest.fixture
def blank_db(db_path: Path) -> Path:
    """Same database with all starter records removed, for tests that count or list records."""
    with transaction(db_path) as connection:
        for table in (
            "publication_theory_links",
            "research_publications",
            "psychological_theories",
            "case_technique_links",
            "threat_cases",
            "research_tasks",
            "research_notes",
        ):
            connection.execute(f"DELETE FROM {table}")
    return db_path


@pytest.fixture
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the app at a temporary database through SIREN_DB_PATH."""
    path = tmp_path / "app_test.sqlite3"
    monkeypatch.setenv("SIREN_DB_PATH", str(path))
    return path
