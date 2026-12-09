# CLAUDE.md: persistent context for Project S.I.R.E.N.

Read this file first in every session. It records decisions and rules that the code does not show.

## Project identity

- **Project S.I.R.E.N.** (Social Influence and Relational Exposure Nexus), by Shavvon A. Cintron,
  under the Siren of the Cyber Sea brand.
- Local, offline, single-user research platform. Streamlit + SQLite + pandas + Plotly.
- The owner is learning Python and data analytics. Explain changes in plain language.

## Non-negotiable research and safety rules

These come from the project brief and must not be relaxed by any feature request:

1. **Never** build an offensive social engineering toolkit, automated seduction system, individual
   vulnerability or susceptibility profiler, or anything that targets real people.
2. **Never** score individuals or demographic groups for manipulation susceptibility or
   exploitability, and never rank groups.
3. **Never** recruit, contact, or deceive participants. No live experiments.
4. **Never** collect passwords, credentials, private conversations, precise locations, real dating
   profiles, or identifying information.
5. **Never** fabricate citations, statistics, threat intelligence, incident details, or results.
   Mark anything not confirmed as requiring verification. A feature with no real data shows an
   empty state, not invented numbers.
6. **Never** claim ethics approval. Never call a proposed concept (SIREN-001..005, Emotional
   Privilege Escalation, The Siren Effect, etc.) an established scientific theory.
7. Keep **synthetic** and **empirical** data separate and labeled. Do not auto-include participant
   records in demo databases. Require researcher confirmation before importing empirical data.
8. Uploaded files are never executed and never transmitted. No facial recognition. No reverse
   searches against real people.
9. No telemetry, analytics, or external calls. Local-only server by default.
10. Do not give false "verified" results for missing tools (e.g. C2PA). Say the tool is unavailable.

## Architecture decisions (ADRs)

- **ADR-01 Layers.** `siren/` holds business logic and database code. `views/` and
  `siren/components/` hold Streamlit UI. Services never import Streamlit, so they are testable.
- **ADR-02 Entry point.** `app.py` sets up `st.navigation` with sections. The Command Center lives in
  `views/00_Command_Center.py`, not in `app.py`, so every module uses the same pattern.
  The page folder is named `views/`, **not** `pages/`. Streamlit's automatic `pages/` discovery
  takes over on a first load of a module URL (for example `/Mind`) and replaces the grouped sidebar with
  a flat list. This was reproduced in Streamlit 1.68. Do not rename the folder back to `pages/`.
- **ADR-03 Database.** Python `sqlite3` with plain SQL DDL in `siren/database/schema.py`. Foreign keys
  are enforced on every connection; WAL journal mode. Schema changes go in `MIGRATIONS` with a bumped
  `SCHEMA_VERSION`. Initialization never drops tables.
- **ADR-04 Controlled vocabularies.** Allowed values live in `siren/models/vocabulary.py` and generate the
  SQL `CHECK` constraints. Do not hard-code value lists elsewhere.
- **ADR-05 Python version.** Support 3.11 and 3.12. The development sandbox uses 3.12.3. Python 3.13 is not
  yet declared as supported (`requires-python = ">=3.11,<3.13"`).
- **ADR-06 Dark theme first.** Streamlit's theme is set in `.streamlit/config.toml`. Light mode is
  planned; the preference is stored now.
- **ADR-07 Local database location.** Default `data/local/siren.sqlite3` (gitignored). Override with the
  `SIREN_DB_PATH` environment variable. Tests always use a temporary database.
- **ADR-08 Seeding.** Only the five proposed projects and app settings are seeded. Literature, theories,
  and cases must come from the researcher or from verified sources, added in Phase 2.
- **ADR-09 Health reporting.** Optional tools (ExifTool, C2PA tool) are reported as "Optional (not
  installed)"; they never count as failures.

## Development conventions

- Python 3.11/3.12, type hints on public functions, `from __future__ import annotations`.
- Lint and format with **ruff** (`ruff check .`, `ruff format .`). Line length 110.
  SQL DDL and CSS are exempt from E501 (see `pyproject.toml`).
- Every SQL statement uses **parameters** (`?`). Never build values into SQL strings. Table and column
  names come only from code constants.
- Validate user input in `siren/validation/` before it reaches the database.
- Exports: sanitize CSV cells (`siren/security/files.py: sanitize_csv_cell`) and build file names with
  `safe_filename`. Never write outside the export folder (`ensure_within`).
- Tests: `pytest`. Unit tests in `tests/unit/`, end-to-end Streamlit tests in `tests/integration/`.
  Use the `db_path` and `isolated_env` fixtures; never touch the real database.
- Do not add a dependency unless it gives a clear benefit. Record it in `requirements.txt`.
- Update `CHANGELOG.md`, `DEVELOPMENT_PLAN.md` (checklist), and `siren/services/roadmap.py` when a phase changes.
- Do not add model identifiers, tool names, or AI attribution to code comments, docs, or commit
  messages beyond the attribution lines the session requests.

## Working agreement for future sessions

- Resume from the **first unchecked item** in `DEVELOPMENT_PLAN.md`.
- Before claiming a feature works, run the tests and start the app (`streamlit run app.py`).
- Do not mark a module complete because its page exists. Completion means tests cover it.
- Do not `git push` or publish. Ask first for anything external or destructive.
- Do not delete researcher data or the local database without explicit permission.

## Current state

- Phase 1 foundation: complete except the items still unchecked in `DEVELOPMENT_PLAN.md`.
- Phase 2 Research MVP: in progress. Mind (publications, theories, CSV import, BibTeX/RIS), Intel, and Research
  Journal are built. Open items are listed in `DEVELOPMENT_PLAN.md`.
- 187 tests (unit and integration) pass on Python 3.12.3. Ruff is clean.
- Open question: ADR-08 says only projects and settings are seeded. Phase 2 also seeds starter theories,
  references, placeholders, and a roadmap. Decide whether to amend ADR-08 or remove those seeds.
