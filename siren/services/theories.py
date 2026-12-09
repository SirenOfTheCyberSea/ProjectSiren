"""Psychological theory library: validated CRUD and links to publications.

Each theory carries a ``theory_status`` that says how strong the evidence is. A theory record
never claims more than its status allows. Popular literature is labeled as such.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from siren.database.connection import connect, transaction
from siren.models import vocabulary as v
from siren.services.codes import next_code
from siren.validation import validators as val
from siren.validation.validators import ValidationError

TEXT_LIMITS: dict[str, int] = {
    "category": 100,
    "description": 5000,
    "cybersecurity_relevance": 5000,
    "research_gaps": 5000,
}

STATUS_LABELS: dict[str, str] = {
    "established_concept": "Established concept (verify the source)",
    "proposed_hypothesis": "Proposed hypothesis",
    "popular_literature": "Popular literature (not peer-reviewed evidence)",
    "project_concept": "SIREN project concept (not an established theory)",
}


class TheoryNotFoundError(LookupError):
    """No theory has the requested id or code."""


def validate_theory(data: dict[str, Any]) -> dict[str, Any]:
    cleaned: dict[str, Any] = {"name": val.require_text(data.get("name"), "Theory name", 200)}
    for field, limit in TEXT_LIMITS.items():
        cleaned[field] = val.optional_text(data.get(field), field.replace("_", " ").capitalize(), limit)
    status = (data.get("theory_status") or "proposed_hypothesis").strip()
    if status not in v.THEORY_STATUSES:
        raise ValidationError(f"Theory status must be one of: {', '.join(v.THEORY_STATUSES)}.")
    cleaned["theory_status"] = status
    verification = (data.get("verification_status") or "requires_verification").strip()
    if verification not in v.VERIFICATION_STATUSES:
        raise ValidationError("Verification status is not a recognized value.")
    cleaned["verification_status"] = verification
    return cleaned


def _ensure_name_free(connection: sqlite3.Connection, name: str, exclude_id: int | None) -> None:
    row = connection.execute(
        "SELECT theory_code FROM psychological_theories WHERE LOWER(name) = LOWER(?) AND id IS NOT ?",
        (name, exclude_id),
    ).fetchone()
    if row is not None:
        raise ValidationError(f"A theory named '{name}' already exists as {row['theory_code']}.")


def create_theory(db_path, data: dict[str, Any]) -> str:
    cleaned = validate_theory(data)
    with transaction(db_path) as connection:
        _ensure_name_free(connection, cleaned["name"], None)
        code = next_code(connection, "psychological_theories", "theory_code", "THY")
        columns = ["theory_code", *cleaned]
        connection.execute(
            f"INSERT INTO psychological_theories ({', '.join(columns)}) "
            f"VALUES ({', '.join('?' for _ in columns)})",
            (code, *cleaned.values()),
        )
    return code


def update_theory(db_path, theory_id: int, data: dict[str, Any]) -> None:
    cleaned = validate_theory(data)
    with transaction(db_path) as connection:
        if (
            connection.execute("SELECT 1 FROM psychological_theories WHERE id = ?", (theory_id,)).fetchone()
            is None
        ):
            raise TheoryNotFoundError(f"No theory with id {theory_id}.")
        _ensure_name_free(connection, cleaned["name"], theory_id)
        assignments = ", ".join(f"{c} = ?" for c in cleaned)
        connection.execute(
            f"UPDATE psychological_theories SET {assignments}, "
            "updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (*cleaned.values(), theory_id),
        )


def delete_theory(db_path, theory_id: int) -> bool:
    with transaction(db_path) as connection:
        return (
            connection.execute("DELETE FROM psychological_theories WHERE id = ?", (theory_id,)).rowcount > 0
        )


def _rows(db_path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    connection = connect(db_path)
    try:
        return [{k: row[k] for k in row.keys()} for row in connection.execute(sql, params).fetchall()]
    finally:
        connection.close()


def get_theory(db_path, theory_id: int) -> dict[str, Any] | None:
    found = _rows(db_path, "SELECT * FROM psychological_theories WHERE id = ?", (theory_id,))
    return found[0] if found else None


def get_theory_by_code(db_path, code: str) -> dict[str, Any] | None:
    found = _rows(
        db_path, "SELECT * FROM psychological_theories WHERE theory_code = ?", (code.strip().upper(),)
    )
    return found[0] if found else None


def list_theories(
    db_path, *, search: str = "", theory_status: str = "", category: str = ""
) -> list[dict[str, Any]]:
    clauses, params = [], []
    if search.strip():
        pattern = "%" + search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        clauses.append(
            "(name LIKE ? ESCAPE '\\' OR description LIKE ? ESCAPE '\\' OR category LIKE ? ESCAPE '\\')"
        )
        params.extend([pattern] * 3)
    if theory_status:
        clauses.append("theory_status = ?")
        params.append(theory_status)
    if category.strip():
        clauses.append("category = ?")
        params.append(category.strip())
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return _rows(db_path, f"SELECT * FROM psychological_theories {where} ORDER BY theory_code", tuple(params))


def link_publication(db_path, theory_id: int, publication_id: int) -> None:
    with transaction(db_path) as connection:
        connection.execute(
            "INSERT OR IGNORE INTO publication_theory_links (publication_id, theory_id) VALUES (?, ?)",
            (publication_id, theory_id),
        )


def unlink_publication(db_path, theory_id: int, publication_id: int) -> None:
    with transaction(db_path) as connection:
        connection.execute(
            "DELETE FROM publication_theory_links WHERE publication_id = ? AND theory_id = ?",
            (publication_id, theory_id),
        )


def publications_for_theory(db_path, theory_id: int) -> list[dict[str, Any]]:
    return _rows(
        db_path,
        "SELECT p.id, p.publication_code, p.title, p.publication_year FROM research_publications p "
        "JOIN publication_theory_links l ON l.publication_id = p.id WHERE l.theory_id = ? "
        "ORDER BY p.publication_year, p.id",
        (theory_id,),
    )
