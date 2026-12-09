"""Research Journal: notes, tasks, due dates, and milestones.

Nothing here is pre-completed. The starter roadmap (see ``siren.database.seed``) is only a list of
open tasks that the researcher can edit or delete.
"""

from __future__ import annotations

import re
import sqlite3
from datetime import date
from typing import Any

from siren.database.connection import connect, transaction
from siren.models import vocabulary as v
from siren.validation import validators as val
from siren.validation.validators import ValidationError

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _project_id(connection: sqlite3.Connection, project_code: str) -> int | None:
    if not project_code.strip():
        return None
    row = connection.execute(
        "SELECT id FROM research_projects WHERE project_code = ?", (project_code.strip().upper(),)
    ).fetchone()
    if row is None:
        raise ValidationError(f"No research project with code {project_code.strip().upper()} exists.")
    return int(row["id"])


def _due_date(value: str | None) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    if not _DATE.match(text):
        raise ValidationError("Due date must use the form YYYY-MM-DD, for example 2027-03-31.")
    try:
        date.fromisoformat(text)
    except ValueError as exc:
        raise ValidationError("Due date is not a real calendar date.") from exc
    return text


# --- Notes -------------------------------------------------------------------------------


def validate_note(data: dict[str, Any]) -> dict[str, Any]:
    note_type = (data.get("note_type") or "daily_note").strip()
    if note_type not in v.NOTE_TYPES:
        raise ValidationError("Note type is not a recognized value.")
    return {
        "title": val.require_text(data.get("title"), "Note title", 200),
        "body": val.optional_text(data.get("body"), "Note body", 20000),
        "note_type": note_type,
        "tags": val.parse_tags(data.get("tags")),
    }


def create_note(db_path, data: dict[str, Any], project_code: str = "") -> int:
    cleaned = validate_note(data)
    with transaction(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO research_notes (project_id, note_type, title, body, tags) VALUES (?, ?, ?, ?, ?)",
            (
                _project_id(connection, project_code),
                cleaned["note_type"],
                cleaned["title"],
                cleaned["body"],
                cleaned["tags"],
            ),
        )
        return int(cursor.lastrowid)


def update_note(db_path, note_id: int, data: dict[str, Any]) -> None:
    cleaned = validate_note(data)
    with transaction(db_path) as connection:
        cursor = connection.execute(
            "UPDATE research_notes SET note_type = ?, title = ?, body = ?, tags = ?, "
            "updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (cleaned["note_type"], cleaned["title"], cleaned["body"], cleaned["tags"], note_id),
        )
        if cursor.rowcount == 0:
            raise ValidationError(f"No note with id {note_id}.")


def delete_note(db_path, note_id: int) -> bool:
    with transaction(db_path) as connection:
        return connection.execute("DELETE FROM research_notes WHERE id = ?", (note_id,)).rowcount > 0


def _rows(db_path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    connection = connect(db_path)
    try:
        return [{k: row[k] for k in row.keys()} for row in connection.execute(sql, params).fetchall()]
    finally:
        connection.close()


def list_notes(db_path, *, search: str = "", note_type: str = "") -> list[dict[str, Any]]:
    clauses, params = [], []
    if search.strip():
        pattern = "%" + search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        clauses.append("(title LIKE ? ESCAPE '\\' OR body LIKE ? ESCAPE '\\' OR tags LIKE ? ESCAPE '\\')")
        params.extend([pattern] * 3)
    if note_type:
        clauses.append("note_type = ?")
        params.append(note_type)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return _rows(
        db_path, f"SELECT * FROM research_notes {where} ORDER BY updated_at DESC, id DESC", tuple(params)
    )


def get_note(db_path, note_id: int) -> dict[str, Any] | None:
    found = _rows(db_path, "SELECT * FROM research_notes WHERE id = ?", (note_id,))
    return found[0] if found else None


# --- Tasks -------------------------------------------------------------------------------


def validate_task(data: dict[str, Any]) -> dict[str, Any]:
    status = (data.get("status") or "todo").strip()
    priority = (data.get("priority") or "medium").strip()
    if status not in v.TASK_STATUSES:
        raise ValidationError(f"Task status must be one of: {', '.join(v.TASK_STATUSES)}.")
    if priority not in v.TASK_PRIORITIES:
        raise ValidationError(f"Task priority must be one of: {', '.join(v.TASK_PRIORITIES)}.")
    return {
        "title": val.require_text(data.get("title"), "Task title", 200),
        "description": val.optional_text(data.get("description"), "Task description", 5000),
        "status": status,
        "priority": priority,
        "due_date": _due_date(data.get("due_date")),
        "milestone": val.optional_text(data.get("milestone"), "Milestone", 120),
    }


def create_task(db_path, data: dict[str, Any], project_code: str = "") -> int:
    cleaned = validate_task(data)
    with transaction(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO research_tasks "
            "(project_id, title, description, status, priority, due_date, milestone) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                _project_id(connection, project_code),
                cleaned["title"],
                cleaned["description"],
                cleaned["status"],
                cleaned["priority"],
                cleaned["due_date"],
                cleaned["milestone"],
            ),
        )
        return int(cursor.lastrowid)


def update_task(db_path, task_id: int, data: dict[str, Any]) -> None:
    cleaned = validate_task(data)
    with transaction(db_path) as connection:
        cursor = connection.execute(
            "UPDATE research_tasks SET title = ?, description = ?, status = ?, priority = ?, due_date = ?, "
            "milestone = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (
                cleaned["title"],
                cleaned["description"],
                cleaned["status"],
                cleaned["priority"],
                cleaned["due_date"],
                cleaned["milestone"],
                task_id,
            ),
        )
        if cursor.rowcount == 0:
            raise ValidationError(f"No task with id {task_id}.")


def set_task_status(db_path, task_id: int, status: str) -> None:
    if status not in v.TASK_STATUSES:
        raise ValidationError("Task status is not a recognized value.")
    with transaction(db_path) as connection:
        connection.execute(
            "UPDATE research_tasks SET status = ?, "
            "updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (status, task_id),
        )


def delete_task(db_path, task_id: int) -> bool:
    with transaction(db_path) as connection:
        return connection.execute("DELETE FROM research_tasks WHERE id = ?", (task_id,)).rowcount > 0


def list_tasks(db_path, *, status: str = "", milestone: str = "") -> list[dict[str, Any]]:
    clauses, params = [], []
    if status:
        clauses.append("status = ?")
        params.append(status)
    if milestone.strip():
        clauses.append("milestone = ?")
        params.append(milestone.strip())
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return _rows(
        db_path,
        f"SELECT * FROM research_tasks {where} "
        "ORDER BY (due_date = ''), due_date, CASE priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 "
        "WHEN 'medium' THEN 2 ELSE 3 END, id",
        tuple(params),
    )


def task_summary(db_path) -> dict[str, int]:
    """Counts by status, plus how many open tasks are overdue."""
    tasks = list_tasks(db_path)
    today = date.today().isoformat()
    open_tasks = [t for t in tasks if t["status"] not in ("done", "cancelled")]
    return {
        "total": len(tasks),
        "open": len(open_tasks),
        "done": sum(1 for t in tasks if t["status"] == "done"),
        "overdue": sum(1 for t in open_tasks if t["due_date"] and t["due_date"] < today),
    }
