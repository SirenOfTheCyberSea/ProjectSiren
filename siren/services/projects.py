"""Research project queries (read-only in Phase 1)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from siren.database.connection import connect


@dataclass(frozen=True)
class ResearchProject:
    project_code: str
    title: str
    description: str
    status: str
    label: str


def list_projects(db_path: Path | str) -> list[ResearchProject]:
    """Return all research projects ordered by code."""
    connection = connect(db_path)
    try:
        rows = connection.execute(
            "SELECT project_code, title, description, status, label "
            "FROM research_projects ORDER BY project_code"
        ).fetchall()
    finally:
        connection.close()
    return [
        ResearchProject(
            project_code=row["project_code"],
            title=row["title"],
            description=row["description"],
            status=row["status"],
            label=row["label"],
        )
        for row in rows
    ]


def get_project(db_path: Path | str, code: str) -> ResearchProject | None:
    """Return one project by code, or None."""
    for project in list_projects(db_path):
        if project.project_code == code:
            return project
    return None
