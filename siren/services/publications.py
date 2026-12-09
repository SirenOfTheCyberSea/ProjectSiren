"""Publication library: validated create, read, update, delete, search, and export.

Rules enforced here (not only in the UI):
* A title is required. Everything else is optional.
* DOIs are normalized and must be unique. A duplicate is refused and the existing record is named.
* ``verification_status`` defaults to ``requires_verification``. Nothing sets it to ``verified``
  automatically. Only the researcher can change it, by choosing the value in the form.
* Every query uses ``?`` placeholders. Search text is escaped so ``%`` and ``_`` match literally.
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from pathlib import Path
from typing import Any

from siren.database.connection import connect, transaction
from siren.models import vocabulary as v
from siren.security.files import sanitize_csv_cell
from siren.validation import validators as val
from siren.validation.validators import ValidationError

# Free-text fields and their maximum lengths.
TEXT_LIMITS: dict[str, int] = {
    "authors": 1000,
    "journal_or_publisher": 300,
    "publication_type": 100,
    "category": 100,
    "methodology": 5000,
    "research_question": 2000,
    "key_findings": 5000,
    "limitations": 5000,
    "cybersecurity_relevance": 5000,
    "researcher_notes": 10000,
}

# Columns a researcher may set. ``publication_code`` is generated, never typed.
EDITABLE_COLUMNS: tuple[str, ...] = (
    "title",
    "publication_year",
    "doi",
    "source_url",
    "sample_size",
    "tags",
    "peer_review_status",
    "reading_status",
    "verification_status",
    *TEXT_LIMITS,
)

DEFAULTS: dict[str, str] = {
    "peer_review_status": "unknown",
    "reading_status": "to_read",
    "verification_status": "requires_verification",
}

EXPORT_COLUMNS: tuple[str, ...] = ("publication_code", *EDITABLE_COLUMNS, "created_at", "updated_at")


class DuplicateDOIError(ValidationError):
    """Another publication already uses this DOI."""


class PublicationNotFoundError(LookupError):
    """No publication has the requested id or code."""


def _label(field: str) -> str:
    return field.replace("_", " ").capitalize()


def validate_publication(data: dict[str, Any]) -> dict[str, Any]:
    """Check and clean one publication. Returns only the columns the researcher can set."""
    cleaned: dict[str, Any] = {"title": val.require_text(data.get("title"), "Title", 500)}
    for field, max_length in TEXT_LIMITS.items():
        cleaned[field] = val.optional_text(data.get(field), _label(field), max_length)
    cleaned["publication_year"] = val.validate_year(data.get("publication_year"), "Publication year")
    cleaned["sample_size"] = val.validate_non_negative_int(data.get("sample_size"), "Sample size")
    cleaned["doi"] = val.normalize_doi(data.get("doi"))
    cleaned["source_url"] = val.validate_url(data.get("source_url"), "Source URL")
    cleaned["tags"] = val.parse_tags(data.get("tags"))

    choices = {
        "peer_review_status": v.PEER_REVIEW_STATUSES,
        "reading_status": v.READING_STATUSES,
        "verification_status": v.VERIFICATION_STATUSES,
    }
    for field, allowed in choices.items():
        value = (data.get(field) or DEFAULTS[field]).strip()
        if value not in allowed:
            raise ValidationError(f"{_label(field)} must be one of: {', '.join(allowed)}.")
        cleaned[field] = value
    return cleaned


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}


def _escape_like(text: str) -> str:
    """Escape LIKE wildcards so user text is matched literally."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _ensure_doi_available(connection: sqlite3.Connection, doi: str | None, exclude_id: int | None) -> None:
    if doi is None:
        return
    row = connection.execute(
        "SELECT id, publication_code FROM research_publications WHERE doi = ? AND id IS NOT ?",
        (doi, exclude_id),
    ).fetchone()
    if row is not None:
        raise DuplicateDOIError(
            f"This DOI is already recorded as {row['publication_code']}. "
            "Open that record instead of adding a duplicate."
        )


def _next_code(connection: sqlite3.Connection) -> str:
    """Return the next free ``PUB-NNNN`` code."""
    number = int(connection.execute("SELECT COALESCE(MAX(id), 0) FROM research_publications").fetchone()[0])
    while True:
        number += 1
        code = f"PUB-{number:04d}"
        taken = connection.execute(
            "SELECT 1 FROM research_publications WHERE publication_code = ?", (code,)
        ).fetchone()
        if taken is None:
            return code


def create_publication(db_path: Path | str, data: dict[str, Any]) -> str:
    """Insert a publication and return its generated code (for example ``PUB-0007``)."""
    cleaned = validate_publication(data)
    with transaction(db_path) as connection:
        _ensure_doi_available(connection, cleaned["doi"], exclude_id=None)
        code = _next_code(connection)
        columns = ["publication_code", *cleaned]
        placeholders = ", ".join("?" for _ in columns)
        connection.execute(
            f"INSERT INTO research_publications ({', '.join(columns)}) VALUES ({placeholders})",
            (code, *cleaned.values()),
        )
    return code


def get_publication(db_path: Path | str, publication_id: int) -> dict[str, Any] | None:
    """Return one publication as a dictionary, or None."""
    connection = connect(db_path)
    try:
        row = connection.execute(
            "SELECT * FROM research_publications WHERE id = ?", (publication_id,)
        ).fetchone()
    finally:
        connection.close()
    return _row_to_dict(row) if row is not None else None


def get_publication_by_code(db_path: Path | str, code: str) -> dict[str, Any] | None:
    """Return one publication by its code such as ``PUB-0001``, or None."""
    connection = connect(db_path)
    try:
        row = connection.execute(
            "SELECT * FROM research_publications WHERE publication_code = ?", (code.strip().upper(),)
        ).fetchone()
    finally:
        connection.close()
    return _row_to_dict(row) if row is not None else None


def update_publication(db_path: Path | str, publication_id: int, data: dict[str, Any]) -> None:
    """Replace the editable fields of an existing publication."""
    cleaned = validate_publication(data)
    with transaction(db_path) as connection:
        exists = connection.execute(
            "SELECT 1 FROM research_publications WHERE id = ?", (publication_id,)
        ).fetchone()
        if exists is None:
            raise PublicationNotFoundError(f"No publication with id {publication_id}.")
        _ensure_doi_available(connection, cleaned["doi"], exclude_id=publication_id)
        assignments = ", ".join(f"{column} = ?" for column in cleaned)
        connection.execute(
            f"UPDATE research_publications SET {assignments}, "
            "updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (*cleaned.values(), publication_id),
        )


def delete_publication(db_path: Path | str, publication_id: int) -> bool:
    """Delete a publication. Returns False if it did not exist. The UI must confirm first."""
    with transaction(db_path) as connection:
        cursor = connection.execute("DELETE FROM research_publications WHERE id = ?", (publication_id,))
        return cursor.rowcount > 0


def list_publications(
    db_path: Path | str,
    *,
    search: str = "",
    year_from: int | None = None,
    year_to: int | None = None,
    category: str = "",
    verification_status: str = "",
    reading_status: str = "",
    tag: str = "",
) -> list[dict[str, Any]]:
    """Return publications matching every filter that is set, newest year first."""
    clauses: list[str] = []
    params: list[Any] = []

    text = search.strip()
    if text:
        pattern = f"%{_escape_like(text)}%"
        clauses.append(
            "(title LIKE ? ESCAPE '\\' OR authors LIKE ? ESCAPE '\\' "
            "OR key_findings LIKE ? ESCAPE '\\' OR tags LIKE ? ESCAPE '\\')"
        )
        params.extend([pattern] * 4)
    if year_from is not None:
        clauses.append("publication_year >= ?")
        params.append(year_from)
    if year_to is not None:
        clauses.append("publication_year <= ?")
        params.append(year_to)
    if category.strip():
        clauses.append("category = ?")
        params.append(category.strip())
    if verification_status:
        clauses.append("verification_status = ?")
        params.append(verification_status)
    if reading_status:
        clauses.append("reading_status = ?")
        params.append(reading_status)
    if tag.strip():
        # Tags are stored as "a, b, c". Compare against ",a,b,c," with spaces removed.
        clauses.append("(',' || REPLACE(tags, ' ', '') || ',') LIKE ? ESCAPE '\\'")
        params.append(f"%,{_escape_like(tag.strip().lower())},%")

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    connection = connect(db_path)
    try:
        rows = connection.execute(
            f"SELECT * FROM research_publications {where} "
            "ORDER BY publication_year IS NULL, publication_year DESC, id",
            params,
        ).fetchall()
    finally:
        connection.close()
    return [_row_to_dict(row) for row in rows]


def list_categories(db_path: Path | str) -> list[str]:
    """Return the distinct, non-empty categories currently in use."""
    connection = connect(db_path)
    try:
        rows = connection.execute(
            "SELECT DISTINCT category FROM research_publications WHERE category != '' ORDER BY category"
        ).fetchall()
    finally:
        connection.close()
    return [row["category"] for row in rows]


def export_publications_csv(db_path: Path | str) -> str:
    """Return every publication as CSV text. Risky cells are neutralized against formula injection."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for record in list_publications(db_path):
        writer.writerow({key: sanitize_csv_cell(record.get(key)) for key in EXPORT_COLUMNS})
    return buffer.getvalue()


def export_publications_json(db_path: Path | str) -> str:
    """Return every publication as a JSON list."""
    records = [{key: record.get(key) for key in EXPORT_COLUMNS} for record in list_publications(db_path)]
    return json.dumps(records, indent=2, ensure_ascii=False)
