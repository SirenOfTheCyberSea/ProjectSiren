"""Database-derived metrics for the Command Center.

Every number shown on the homepage is computed here with a real SQL count.
Nothing is hard-coded, so an empty database shows zeros and empty states, not fake progress.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

from siren.database.connection import connect


@dataclass
class CommandCenterMetrics:
    publications: int = 0
    theories: int = 0
    threat_cases: int = 0
    protocols: int = 0
    synthetic_datasets: int = 0
    imported_datasets: int = 0
    analysis_runs: int = 0
    defensive_controls: int = 0
    tasks_total: int = 0
    tasks_completed: int = 0
    notes: int = 0
    reports: int = 0
    protocols_by_ethics_status: dict[str, int] = field(default_factory=dict)

    @property
    def completion_percent(self) -> float:
        """Share of research tasks marked done, 0.0 when there are no tasks."""
        if self.tasks_total == 0:
            return 0.0
        return round(100.0 * self.tasks_completed / self.tasks_total, 1)


def _count(connection: sqlite3.Connection, sql: str, params: tuple = ()) -> int:
    row = connection.execute(sql, params).fetchone()
    return int(row[0]) if row is not None else 0


def collect_command_center_metrics(db_path: Path | str) -> CommandCenterMetrics:
    """Read all homepage counts in one connection."""
    connection = connect(db_path)
    try:
        metrics = CommandCenterMetrics(
            publications=_count(connection, "SELECT COUNT(*) FROM research_publications"),
            theories=_count(connection, "SELECT COUNT(*) FROM psychological_theories"),
            threat_cases=_count(
                connection, "SELECT COUNT(*) FROM threat_cases WHERE case_code NOT LIKE 'PH-%'"
            ),
            protocols=_count(connection, "SELECT COUNT(*) FROM study_protocols"),
            synthetic_datasets=_count(
                connection,
                "SELECT COUNT(*) FROM dataset_registry WHERE data_class = ?",
                ("synthetic",),
            ),
            imported_datasets=_count(
                connection,
                "SELECT COUNT(*) FROM dataset_registry WHERE data_class != ?",
                ("synthetic",),
            ),
            analysis_runs=_count(connection, "SELECT COUNT(*) FROM analysis_runs"),
            defensive_controls=_count(connection, "SELECT COUNT(*) FROM defensive_controls"),
            tasks_total=_count(connection, "SELECT COUNT(*) FROM research_tasks"),
            tasks_completed=_count(
                connection, "SELECT COUNT(*) FROM research_tasks WHERE status = ?", ("done",)
            ),
            notes=_count(connection, "SELECT COUNT(*) FROM research_notes"),
            reports=_count(connection, "SELECT COUNT(*) FROM reports"),
        )
        rows = connection.execute(
            "SELECT ethics_review_status, COUNT(*) AS n FROM study_protocols "
            "GROUP BY ethics_review_status ORDER BY ethics_review_status"
        ).fetchall()
        metrics.protocols_by_ethics_status = {row["ethics_review_status"]: row["n"] for row in rows}
        return metrics
    finally:
        connection.close()
