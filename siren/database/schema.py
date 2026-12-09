"""SQL schema for Project S.I.R.E.N.

The schema is plain SQL so researchers can read it and reviewers can audit it.
Conventions used in every table:

* ``id`` is an INTEGER primary key; ``*_code`` columns are human-readable
  unique identifiers (for example ``SIREN-001``).
* ``created_at`` / ``updated_at`` are ISO-8601 UTC timestamps.
* Enumerated values are enforced with CHECK constraints generated from
  ``siren.models.vocabulary``.
* Foreign keys are enforced (``PRAGMA foreign_keys = ON`` is set per connection).

Schema changes: add a new entry to ``MIGRATIONS`` and bump ``SCHEMA_VERSION``.
Initialization never drops tables, so existing research records are kept.
See docs/database_schema.md for the entity relationship diagram.
"""

from __future__ import annotations

from siren.models import vocabulary as v

SCHEMA_VERSION = 1

# Default value for timestamp columns (UTC, millisecond precision).
_TS_DEFAULT = "TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))"


def _check(column: str, values: tuple[str, ...]) -> str:
    """Build a SQL CHECK expression that restricts ``column`` to ``values``."""
    quoted = ", ".join(f"'{value}'" for value in values)
    return f"CHECK ({column} IN ({quoted}))"


SCHEMA_VERSIONS_TABLE = f"""
CREATE TABLE IF NOT EXISTS schema_versions (
    version      INTEGER PRIMARY KEY,
    applied_at   {_TS_DEFAULT},
    description  TEXT NOT NULL
)
"""

TABLES: tuple[str, ...] = (
    f"""
    CREATE TABLE IF NOT EXISTS app_settings (
        key         TEXT PRIMARY KEY,
        value       TEXT NOT NULL DEFAULT '',
        updated_at  {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS research_projects (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        project_code TEXT NOT NULL UNIQUE,
        title        TEXT NOT NULL,
        description  TEXT NOT NULL DEFAULT '',
        status       TEXT NOT NULL DEFAULT 'proposed' {_check("status", v.PROJECT_STATUSES)},
        label        TEXT NOT NULL DEFAULT 'Proposed research project. Not tested.',
        created_at   {_TS_DEFAULT},
        updated_at   {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS research_publications (
        id                     INTEGER PRIMARY KEY AUTOINCREMENT,
        publication_code       TEXT NOT NULL UNIQUE,
        title                  TEXT NOT NULL,
        authors                TEXT NOT NULL DEFAULT '',
        publication_year       INTEGER CHECK (publication_year IS NULL OR publication_year BETWEEN 1800 AND 2100),
        journal_or_publisher   TEXT NOT NULL DEFAULT '',
        doi                    TEXT UNIQUE,
        source_url             TEXT NOT NULL DEFAULT '',
        category               TEXT NOT NULL DEFAULT '',
        publication_type       TEXT NOT NULL DEFAULT '',
        peer_review_status     TEXT NOT NULL DEFAULT 'unknown' {_check("peer_review_status", v.PEER_REVIEW_STATUSES)},
        methodology            TEXT NOT NULL DEFAULT '',
        sample_size            INTEGER CHECK (sample_size IS NULL OR sample_size >= 0),
        research_question      TEXT NOT NULL DEFAULT '',
        key_findings           TEXT NOT NULL DEFAULT '',
        limitations            TEXT NOT NULL DEFAULT '',
        cybersecurity_relevance TEXT NOT NULL DEFAULT '',
        researcher_notes       TEXT NOT NULL DEFAULT '',
        tags                   TEXT NOT NULL DEFAULT '',
        reading_status         TEXT NOT NULL DEFAULT 'to_read' {_check("reading_status", v.READING_STATUSES)},
        verification_status    TEXT NOT NULL DEFAULT 'requires_verification' {_check("verification_status", v.VERIFICATION_STATUSES)},
        created_at             {_TS_DEFAULT},
        updated_at             {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS psychological_theories (
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        theory_code             TEXT NOT NULL UNIQUE,
        name                    TEXT NOT NULL,
        category                TEXT NOT NULL DEFAULT '',
        description             TEXT NOT NULL DEFAULT '',
        theory_status           TEXT NOT NULL DEFAULT 'proposed_hypothesis' {_check("theory_status", v.THEORY_STATUSES)},
        cybersecurity_relevance TEXT NOT NULL DEFAULT '',
        research_gaps           TEXT NOT NULL DEFAULT '',
        verification_status     TEXT NOT NULL DEFAULT 'requires_verification' {_check("verification_status", v.VERIFICATION_STATUSES)},
        created_at              {_TS_DEFAULT},
        updated_at              {_TS_DEFAULT}
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS publication_theory_links (
        publication_id INTEGER NOT NULL REFERENCES research_publications(id) ON DELETE CASCADE,
        theory_id      INTEGER NOT NULL REFERENCES psychological_theories(id) ON DELETE CASCADE,
        PRIMARY KEY (publication_id, theory_id)
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS threat_cases (
        id                        INTEGER PRIMARY KEY AUTOINCREMENT,
        case_code                 TEXT NOT NULL UNIQUE,
        case_name                 TEXT NOT NULL,
        incident_year             INTEGER CHECK (incident_year IS NULL OR incident_year BETWEEN 1950 AND 2100),
        threat_actor              TEXT NOT NULL DEFAULT '',
        attribution_confidence    TEXT NOT NULL DEFAULT 'none' {_check("attribution_confidence", v.ATTRIBUTION_CONFIDENCE)},
        incident_category         TEXT NOT NULL DEFAULT '',
        public_summary            TEXT NOT NULL DEFAULT '',
        documented_behavior       TEXT NOT NULL DEFAULT '',
        affected_asset_category   TEXT NOT NULL DEFAULT '',
        documented_impact         TEXT NOT NULL DEFAULT '',
        evidence_confidence       TEXT NOT NULL DEFAULT 'unverified' {_check("evidence_confidence", v.EVIDENCE_CONFIDENCE)},
        researcher_interpretation TEXT NOT NULL DEFAULT '',
        defensive_controls        TEXT NOT NULL DEFAULT '',
        primary_source_url        TEXT NOT NULL DEFAULT '',
        secondary_source_url      TEXT NOT NULL DEFAULT '',
        source_publication_date   TEXT NOT NULL DEFAULT '',
        date_verified             TEXT NOT NULL DEFAULT '',
        research_limitations      TEXT NOT NULL DEFAULT '',
        verification_status       TEXT NOT NULL DEFAULT 'requires_verification' {_check("verification_status", v.VERIFICATION_STATUSES)},
        created_at                {_TS_DEFAULT},
        updated_at                {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS attack_techniques (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        technique_id    TEXT NOT NULL UNIQUE,
        name            TEXT NOT NULL,
        tactic          TEXT NOT NULL DEFAULT '',
        description     TEXT NOT NULL DEFAULT '',
        created_at      {_TS_DEFAULT},
        updated_at      {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS case_technique_links (
        case_id          INTEGER NOT NULL REFERENCES threat_cases(id) ON DELETE CASCADE,
        technique_id     INTEGER NOT NULL REFERENCES attack_techniques(id) ON DELETE CASCADE,
        mapping_status   TEXT NOT NULL DEFAULT 'proposed' {_check("mapping_status", v.MAPPING_STATUSES)},
        evidence_note    TEXT NOT NULL DEFAULT '',
        PRIMARY KEY (case_id, technique_id)
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS study_protocols (
        id                         INTEGER PRIMARY KEY AUTOINCREMENT,
        study_code                 TEXT NOT NULL UNIQUE,
        title                      TEXT NOT NULL,
        research_question          TEXT NOT NULL DEFAULT '',
        research_objectives        TEXT NOT NULL DEFAULT '',
        literature_foundation      TEXT NOT NULL DEFAULT '',
        independent_variables      TEXT NOT NULL DEFAULT '',
        dependent_variables        TEXT NOT NULL DEFAULT '',
        control_variables          TEXT NOT NULL DEFAULT '',
        primary_outcome            TEXT NOT NULL DEFAULT '',
        secondary_outcomes         TEXT NOT NULL DEFAULT '',
        hypotheses                 TEXT NOT NULL DEFAULT '',
        inclusion_criteria         TEXT NOT NULL DEFAULT '',
        exclusion_criteria         TEXT NOT NULL DEFAULT '',
        recruitment_plan           TEXT NOT NULL DEFAULT '',
        consent_requirements       TEXT NOT NULL DEFAULT '',
        data_minimization_plan     TEXT NOT NULL DEFAULT '',
        data_retention_plan        TEXT NOT NULL DEFAULT '',
        proposed_sample_size       INTEGER CHECK (proposed_sample_size IS NULL OR proposed_sample_size >= 0),
        sample_size_justification  TEXT NOT NULL DEFAULT '',
        analysis_plan              TEXT NOT NULL DEFAULT '',
        research_limitations       TEXT NOT NULL DEFAULT '',
        ethics_review_status       TEXT NOT NULL DEFAULT 'not_started' {_check("ethics_review_status", v.ETHICS_REVIEW_STATUSES)},
        project_id                 INTEGER REFERENCES research_projects(id) ON DELETE SET NULL,
        created_at                 {_TS_DEFAULT},
        updated_at                 {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS dataset_registry (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_code    TEXT NOT NULL UNIQUE,
        name            TEXT NOT NULL,
        data_class      TEXT NOT NULL {_check("data_class", v.DATA_CLASSES)},
        description     TEXT NOT NULL DEFAULT '',
        provenance      TEXT NOT NULL DEFAULT '',
        consent_status  TEXT NOT NULL DEFAULT '',
        row_count       INTEGER CHECK (row_count IS NULL OR row_count >= 0),
        is_simulation   INTEGER NOT NULL DEFAULT 0 CHECK (is_simulation IN (0, 1)),
        seed            INTEGER,
        created_at      {_TS_DEFAULT},
        updated_at      {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS synthetic_records (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id    INTEGER NOT NULL REFERENCES dataset_registry(id) ON DELETE CASCADE,
        record_index  INTEGER NOT NULL CHECK (record_index >= 0),
        payload_json  TEXT NOT NULL,
        created_at    {_TS_DEFAULT},
        UNIQUE (dataset_id, record_index)
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS analysis_runs (
        id                INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id        INTEGER REFERENCES dataset_registry(id) ON DELETE SET NULL,
        analysis_type     TEXT NOT NULL,
        parameters_json   TEXT NOT NULL DEFAULT '{{}}',
        result_json       TEXT NOT NULL DEFAULT '{{}}',
        created_at        {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS evidence_reports (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        title           TEXT NOT NULL,
        file_name       TEXT NOT NULL DEFAULT '',
        file_type       TEXT NOT NULL DEFAULT '',
        file_size_bytes INTEGER CHECK (file_size_bytes IS NULL OR file_size_bytes >= 0),
        sha256          TEXT NOT NULL DEFAULT '',
        sha512          TEXT NOT NULL DEFAULT '',
        report_json     TEXT NOT NULL DEFAULT '{{}}',
        created_at      {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS defensive_controls (
        id                   INTEGER PRIMARY KEY AUTOINCREMENT,
        control_code         TEXT NOT NULL UNIQUE,
        name                 TEXT NOT NULL,
        siren_pillar         TEXT {_check("siren_pillar", v.SIREN_PILLARS)} ,
        category             TEXT NOT NULL DEFAULT '',
        description          TEXT NOT NULL DEFAULT '',
        framework_mappings   TEXT NOT NULL DEFAULT '',
        mapping_status       TEXT NOT NULL DEFAULT 'proposed' {_check("mapping_status", v.MAPPING_STATUSES)},
        effectiveness_status TEXT NOT NULL DEFAULT 'not_evaluated',
        created_at           {_TS_DEFAULT},
        updated_at           {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS research_notes (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id  INTEGER REFERENCES research_projects(id) ON DELETE SET NULL,
        note_type   TEXT NOT NULL DEFAULT 'daily_note' {_check("note_type", v.NOTE_TYPES)},
        title       TEXT NOT NULL,
        body        TEXT NOT NULL DEFAULT '',
        tags        TEXT NOT NULL DEFAULT '',
        created_at  {_TS_DEFAULT},
        updated_at  {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS research_tasks (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id   INTEGER REFERENCES research_projects(id) ON DELETE SET NULL,
        title        TEXT NOT NULL,
        description  TEXT NOT NULL DEFAULT '',
        status       TEXT NOT NULL DEFAULT 'todo' {_check("status", v.TASK_STATUSES)},
        priority     TEXT NOT NULL DEFAULT 'medium' {_check("priority", v.TASK_PRIORITIES)},
        due_date     TEXT NOT NULL DEFAULT '',
        milestone    TEXT NOT NULL DEFAULT '',
        created_at   {_TS_DEFAULT},
        updated_at   {_TS_DEFAULT}
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS reports (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        report_type    TEXT NOT NULL,
        title          TEXT NOT NULL,
        export_format  TEXT NOT NULL DEFAULT 'markdown',
        file_name      TEXT NOT NULL DEFAULT '',
        metadata_json  TEXT NOT NULL DEFAULT '{{}}',
        created_at     {_TS_DEFAULT}
    )
    """,
)

INDEXES: tuple[str, ...] = (
    "CREATE INDEX IF NOT EXISTS ix_publications_year ON research_publications (publication_year)",
    "CREATE INDEX IF NOT EXISTS ix_publications_category ON research_publications (category)",
    "CREATE INDEX IF NOT EXISTS ix_publications_verification ON research_publications (verification_status)",
    "CREATE INDEX IF NOT EXISTS ix_threat_cases_category ON threat_cases (incident_category)",
    "CREATE INDEX IF NOT EXISTS ix_threat_cases_year ON threat_cases (incident_year)",
    "CREATE INDEX IF NOT EXISTS ix_case_links_technique ON case_technique_links (technique_id)",
    "CREATE INDEX IF NOT EXISTS ix_protocols_project ON study_protocols (project_id)",
    "CREATE INDEX IF NOT EXISTS ix_synthetic_dataset ON synthetic_records (dataset_id)",
    "CREATE INDEX IF NOT EXISTS ix_notes_project ON research_notes (project_id)",
    "CREATE INDEX IF NOT EXISTS ix_tasks_status ON research_tasks (status)",
    "CREATE INDEX IF NOT EXISTS ix_tasks_project ON research_tasks (project_id)",
)

# Migration history. Version 1 is the initial schema, applied by
# ``siren.database.initialize``. Add future migrations as (version, description, [statements]).
MIGRATIONS: tuple[tuple[int, str, tuple[str, ...]], ...] = (
    (1, "Initial MVP schema (foundation tables, indexes, controlled vocabularies)", TABLES + INDEXES),
)
