"""SIREN Intel: documented threat cases, ATT&CK technique mappings, timeline, and export.

Rules:
* Records describe only what the researcher has entered from public sources. No details are invented.
* A technique mapping is "documented" only when it carries an evidence note. Without one, it can only be
  saved as "proposed". This keeps traceability visible.
* Placeholder records (codes starting with ``PH-``) are excluded from headline counts.
* No victim enumeration, targeting, or individual susceptibility scoring exists anywhere in this module.
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from typing import Any

from siren.database.connection import connect, transaction
from siren.models import vocabulary as v
from siren.security.files import sanitize_csv_cell
from siren.services.codes import next_code
from siren.validation import validators as val
from siren.validation.validators import ValidationError

TEXT_LIMITS: dict[str, int] = {
    "threat_actor": 200,
    "incident_category": 100,
    "public_summary": 5000,
    "documented_behavior": 5000,
    "affected_asset_category": 200,
    "documented_impact": 5000,
    "researcher_interpretation": 5000,
    "defensive_controls": 5000,
    "source_publication_date": 50,
    "date_verified": 50,
    "research_limitations": 5000,
}

EXPORT_COLUMNS = (
    "case_code",
    "case_name",
    "incident_year",
    "threat_actor",
    "attribution_confidence",
    "incident_category",
    "public_summary",
    "documented_behavior",
    "affected_asset_category",
    "documented_impact",
    "evidence_confidence",
    "researcher_interpretation",
    "defensive_controls",
    "primary_source_url",
    "secondary_source_url",
    "source_publication_date",
    "date_verified",
    "research_limitations",
    "verification_status",
)


class CaseNotFoundError(LookupError):
    """No threat case has the requested id."""


def validate_case(data: dict[str, Any]) -> dict[str, Any]:
    cleaned: dict[str, Any] = {"case_name": val.require_text(data.get("case_name"), "Case name", 200)}
    cleaned["incident_year"] = val.validate_year(data.get("incident_year"), "Incident year", minimum=1950)
    for field, limit in TEXT_LIMITS.items():
        cleaned[field] = val.optional_text(data.get(field), field.replace("_", " ").capitalize(), limit)
    cleaned["primary_source_url"] = val.validate_url(data.get("primary_source_url"), "Primary source URL")
    cleaned["secondary_source_url"] = val.validate_url(
        data.get("secondary_source_url"), "Secondary source URL"
    )

    choices = {
        "attribution_confidence": (v.ATTRIBUTION_CONFIDENCE, "none"),
        "evidence_confidence": (v.EVIDENCE_CONFIDENCE, "unverified"),
        "verification_status": (v.VERIFICATION_STATUSES, "requires_verification"),
    }
    for field, (allowed, default) in choices.items():
        value = (data.get(field) or default).strip()
        if value not in allowed:
            raise ValidationError(
                f"{field.replace('_', ' ').capitalize()} must be one of: {', '.join(allowed)}."
            )
        cleaned[field] = value
    return cleaned


def _ensure_name_free(connection: sqlite3.Connection, name: str, exclude_id: int | None) -> None:
    row = connection.execute(
        "SELECT case_code FROM threat_cases WHERE LOWER(case_name) = LOWER(?) AND id IS NOT ?",
        (name, exclude_id),
    ).fetchone()
    if row is not None:
        raise ValidationError(f"A case named '{name}' already exists as {row['case_code']}.")


def create_case(db_path, data: dict[str, Any]) -> str:
    cleaned = validate_case(data)
    with transaction(db_path) as connection:
        _ensure_name_free(connection, cleaned["case_name"], None)
        code = next_code(connection, "threat_cases", "case_code", "INTEL")
        columns = ["case_code", *cleaned]
        connection.execute(
            f"INSERT INTO threat_cases ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
            (code, *cleaned.values()),
        )
    return code


def update_case(db_path, case_id: int, data: dict[str, Any]) -> None:
    cleaned = validate_case(data)
    with transaction(db_path) as connection:
        if connection.execute("SELECT 1 FROM threat_cases WHERE id = ?", (case_id,)).fetchone() is None:
            raise CaseNotFoundError(f"No case with id {case_id}.")
        _ensure_name_free(connection, cleaned["case_name"], case_id)
        assignments = ", ".join(f"{c} = ?" for c in cleaned)
        connection.execute(
            f"UPDATE threat_cases SET {assignments}, "
            "updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = ?",
            (*cleaned.values(), case_id),
        )


def delete_case(db_path, case_id: int) -> bool:
    with transaction(db_path) as connection:
        return connection.execute("DELETE FROM threat_cases WHERE id = ?", (case_id,)).rowcount > 0


def _rows(db_path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    connection = connect(db_path)
    try:
        return [{k: row[k] for k in row.keys()} for row in connection.execute(sql, params).fetchall()]
    finally:
        connection.close()


def get_case(db_path, case_id: int) -> dict[str, Any] | None:
    found = _rows(db_path, "SELECT * FROM threat_cases WHERE id = ?", (case_id,))
    return found[0] if found else None


def get_case_by_code(db_path, code: str) -> dict[str, Any] | None:
    found = _rows(db_path, "SELECT * FROM threat_cases WHERE case_code = ?", (code.strip().upper(),))
    return found[0] if found else None


def list_cases(
    db_path,
    *,
    search: str = "",
    incident_category: str = "",
    evidence_confidence: str = "",
    technique_code: str = "",
) -> list[dict[str, Any]]:
    clauses, params = [], []
    if search.strip():
        pattern = "%" + search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        clauses.append(
            "(case_name LIKE ? ESCAPE '\\' OR public_summary LIKE ? ESCAPE '\\' "
            "OR documented_behavior LIKE ? ESCAPE '\\' OR threat_actor LIKE ? ESCAPE '\\')"
        )
        params.extend([pattern] * 4)
    if incident_category:
        clauses.append("incident_category = ?")
        params.append(incident_category)
    if evidence_confidence:
        clauses.append("evidence_confidence = ?")
        params.append(evidence_confidence)
    if technique_code.strip():
        clauses.append(
            "id IN (SELECT l.case_id FROM case_technique_links l JOIN attack_techniques t "
            "ON t.id = l.technique_id WHERE t.technique_id = ?)"
        )
        params.append(technique_code.strip().upper())
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return _rows(
        db_path,
        f"SELECT * FROM threat_cases {where} ORDER BY incident_year IS NULL, incident_year, id",
        tuple(params),
    )


def timeline(db_path) -> list[dict[str, Any]]:
    """Cases with a known incident year, oldest first. Placeholders are included but marked by code."""
    return [c for c in list_cases(db_path) if c["incident_year"] is not None]


def headline_case_count(db_path) -> int:
    """Count of real (non-placeholder) cases, used on the Command Center."""
    return len(_rows(db_path, "SELECT id FROM threat_cases WHERE case_code NOT LIKE 'PH-%'"))


# --- ATT&CK techniques ------------------------------------------------------------------


def list_techniques(db_path) -> list[dict[str, Any]]:
    return _rows(db_path, "SELECT * FROM attack_techniques ORDER BY technique_id")


def link_technique(
    db_path, case_id: int, technique_code: str, mapping_status: str, evidence_note: str = ""
) -> None:
    """Attach a technique to a case.

    A ``documented`` mapping requires an evidence note that says where the behaviour is reported.
    """
    code = technique_code.strip().upper()
    if mapping_status not in v.MAPPING_STATUSES:
        raise ValidationError("Mapping status must be 'documented' or 'proposed'.")
    note = val.optional_text(evidence_note, "Evidence note", 2000)
    if mapping_status == "documented" and not note:
        raise ValidationError(
            "A documented mapping needs an evidence note naming the public source. "
            "Without one, save the mapping as 'proposed'."
        )
    with transaction(db_path) as connection:
        technique = connection.execute(
            "SELECT id FROM attack_techniques WHERE technique_id = ?", (code,)
        ).fetchone()
        if technique is None:
            raise ValidationError(f"{code} is not in the technique list.")
        if connection.execute("SELECT 1 FROM threat_cases WHERE id = ?", (case_id,)).fetchone() is None:
            raise CaseNotFoundError(f"No case with id {case_id}.")
        connection.execute(
            "INSERT INTO case_technique_links (case_id, technique_id, mapping_status, evidence_note) "
            "VALUES (?, ?, ?, ?) ON CONFLICT(case_id, technique_id) DO UPDATE SET "
            "mapping_status = excluded.mapping_status, evidence_note = excluded.evidence_note",
            (case_id, technique["id"], mapping_status, note),
        )


def unlink_technique(db_path, case_id: int, technique_code: str) -> None:
    with transaction(db_path) as connection:
        connection.execute(
            "DELETE FROM case_technique_links WHERE case_id = ? AND technique_id = "
            "(SELECT id FROM attack_techniques WHERE technique_id = ?)",
            (case_id, technique_code.strip().upper()),
        )


def techniques_for_case(db_path, case_id: int) -> list[dict[str, Any]]:
    return _rows(
        db_path,
        "SELECT t.technique_id, t.name, l.mapping_status, l.evidence_note FROM case_technique_links l "
        "JOIN attack_techniques t ON t.id = l.technique_id WHERE l.case_id = ? ORDER BY t.technique_id",
        (case_id,),
    )


# --- Export -------------------------------------------------------------------------------


def export_cases_csv(db_path) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for case in list_cases(db_path):
        writer.writerow({key: sanitize_csv_cell(case.get(key)) for key in EXPORT_COLUMNS})
    return buffer.getvalue()


def export_cases_json(db_path) -> str:
    records = [{key: case.get(key) for key in EXPORT_COLUMNS} for case in list_cases(db_path)]
    return json.dumps(records, indent=2, ensure_ascii=False)
