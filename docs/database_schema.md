# Database schema

Project S.I.R.E.N. uses one **SQLite** file (default `data/local/siren.sqlite3`). The schema is defined in
plain SQL in `siren/database/schema.py`, so you can read it directly.

Current schema version: **1**. The `schema_versions` table records each migration that was applied.

## Conventions

| Convention | Detail |
|---|---|
| Primary keys | `id INTEGER PRIMARY KEY AUTOINCREMENT`. Human-readable codes such as `SIREN-001` or `PUB-0001` are separate `UNIQUE` columns. |
| Timestamps | `created_at` and `updated_at` as ISO-8601 UTC text, set by SQLite. |
| Controlled values | `CHECK` constraints generated from `siren/models/vocabulary.py`. |
| Foreign keys | Enforced on every connection (`PRAGMA foreign_keys = ON`). |
| Parameters | All application queries use `?` placeholders. |
| Initialization | `CREATE TABLE IF NOT EXISTS`. No table is ever dropped by the initializer. |

## Entity relationship diagram

```mermaid
erDiagram
    research_projects ||--o{ study_protocols : "plans (project_id, nullable)"
    research_projects ||--o{ research_notes : "groups (project_id, nullable)"
    research_projects ||--o{ research_tasks : "tracks (project_id, nullable)"
    research_publications ||--o{ publication_theory_links : "discusses"
    psychological_theories ||--o{ publication_theory_links : "is discussed in"
    threat_cases ||--o{ case_technique_links : "maps to"
    attack_techniques ||--o{ case_technique_links : "is mapped from"
    dataset_registry ||--o{ synthetic_records : "contains (synthetic only)"
    dataset_registry ||--o{ analysis_runs : "is analyzed by (nullable)"
    app_settings {
        text key PK
        text value
    }
    schema_versions {
        int version PK
        text description
    }
    research_projects {
        int id PK
        text project_code UK
        text status
        text label
    }
    research_publications {
        int id PK
        text publication_code UK
        text doi UK
        int publication_year
        text peer_review_status
        text verification_status
    }
    psychological_theories {
        int id PK
        text theory_code UK
        text theory_status
    }
    publication_theory_links {
        int publication_id PK
        int theory_id PK
    }
    threat_cases {
        int id PK
        text case_code UK
        int incident_year
        text attribution_confidence
        text evidence_confidence
    }
    attack_techniques {
        int id PK
        text technique_id UK
    }
    case_technique_links {
        int case_id PK
        int technique_id PK
        text mapping_status
    }
    study_protocols {
        int id PK
        text study_code UK
        text ethics_review_status
        int project_id FK
    }
    dataset_registry {
        int id PK
        text dataset_code UK
        text data_class
        int is_simulation
    }
    synthetic_records {
        int id PK
        int dataset_id FK
        int record_index
        text payload_json
    }
    analysis_runs {
        int id PK
        int dataset_id FK
        text analysis_type
    }
    evidence_reports {
        int id PK
        text sha256
        text sha512
    }
    defensive_controls {
        int id PK
        text control_code UK
        text siren_pillar
        text mapping_status
    }
    research_notes {
        int id PK
        int project_id FK
        text note_type
    }
    research_tasks {
        int id PK
        int project_id FK
        text status
        text priority
    }
    reports {
        int id PK
        text report_type
        text export_format
    }
```

Tables with no relationships (by design): `evidence_reports`, `defensive_controls`, `reports`,
`app_settings`, `schema_versions`. The `defensive_controls` table is linked to frameworks through the
`framework_mappings` text field, to keep the first version simple.

## Table reference

| Table | Purpose | Key constraints |
|---|---|---|
| `schema_versions` | Migration history | `version` primary key |
| `app_settings` | Key/value preferences | `key` primary key |
| `research_projects` | Research projects SIREN-001 to 005 (seeded as proposed) | `project_code` unique; `status` checked |
| `research_publications` | Literature records | `publication_code` and `doi` unique; year 1800–2100; `peer_review_status`, `reading_status`, `verification_status` checked |
| `psychological_theories` | Theory library entries | `theory_code` unique; `theory_status` labels the evidence level |
| `publication_theory_links` | Many-to-many publications and theories | composite primary key; cascades on delete |
| `threat_cases` | Documented public incidents | `case_code` unique; year 1950–2100; confidence fields checked |
| `attack_techniques` | MITRE ATT&CK technique reference | `technique_id` unique |
| `case_technique_links` | Case to technique mapping | `mapping_status` = `documented` or `proposed` |
| `study_protocols` | Ethical study protocol drafts | `study_code` unique; `ethics_review_status` checked; sample size ≥ 0 |
| `dataset_registry` | Every dataset and its class | `data_class` = synthetic / public_research / anonymized_empirical / unverified_import |
| `synthetic_records` | Rows of generated synthetic datasets | `(dataset_id, record_index)` unique |
| `analysis_runs` | Saved analysis results (JSON) | optional dataset link |
| `evidence_reports` | Evidence report metadata and hashes | stores hashes, not file contents |
| `defensive_controls` | Shield control library | `siren_pillar` one of S, I, R, E, N (or empty) |
| `research_notes` | Journal notes | optional project link; `note_type` checked |
| `research_tasks` | Task tracker | `status` and `priority` checked |
| `reports` | Generated report metadata | file name only, never the full local path |

## Indexes

Indexes exist on publication year, publication category and verification status, threat-case category
and year, technique links, protocol project, synthetic dataset, note project, and task status and project.

## Privacy design

- Synthetic and empirical data are separated by `dataset_registry.data_class`.
- `synthetic_records` may only be linked to synthetic datasets by convention; the Analytics module will
  enforce this in Phase 3.
- Empirical participant records are not part of the demonstration database. Their storage location is
  a Phase 3 decision and will be documented here.
- No table stores passwords, credentials, or message content.

## Adding a schema change

1. Add the new statements to a new `MIGRATIONS` entry in `siren/database/schema.py` with the next version number.
2. Bump `SCHEMA_VERSION`.
3. Update this document and the Mermaid diagram.
4. Add a test in `tests/unit/test_database.py`.
