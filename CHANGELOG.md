# Changelog

All notable changes to Project S.I.R.E.N. are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- MIT License (`LICENSE`), copyright Shavvon A. Cintron.
- Phase 2 Research MVP, in progress:
  - SIREN Mind theory library: list, filter, edit, delete, and link publications. 17 starter theories are seeded
    and marked requires verification. Evidence-status labels keep project concepts separate from established theory.
  - SIREN Mind CSV import: preview first, refuse bad or duplicate rows, force "requires verification", then confirm.
  - SIREN Mind BibTeX and RIS export, with escaped fields, unique BibTeX keys, and verification notes.
  - SIREN Intel case database with controlled vocabularies, ATT&CK technique mappings (a documented mapping
    needs an evidence note), a timeline, a reference list, and CSV/JSON export. Five placeholder records hold no details.
  - SIREN Research Journal: tasks (status, priority, due dates, milestones, overdue count) and notes (types, tags, search).
  - Starter content seeded once: 7 references (not yet verified against sources), 17 theories, 4 placeholders,
    5 ATT&CK technique labels, and a 7-task open roadmap.
  - Tests: 187 passing (unit and integration), lint clean.

### Removed
- The PH-001 placeholder titled with a personal name, at the owner's request. Existing databases lose it
  only if it is still exactly as seeded; an edited record stays for the researcher to decide.

- Phase 2 start: SIREN Mind publication library (`siren/services/publications.py`, `views/01_Mind.py`).
  Validated create, read, update, and delete; generated `PUB-NNNN` codes; DOI normalization and
  duplicate refusal naming the existing record; search (literal, wildcard-safe), year, category,
  verification, reading-status, and tag filters; CSV and JSON export with formula-injection protection.
  Records start as "requires verification"; nothing is marked verified automatically.
- 26 publication tests (`tests/unit/test_publications.py`) and a Streamlit integration test for adding a record.

### Fixed
- Publication codes no longer jump after seeding (codes now come from a count with collision checks).
- The Mind add form and edit forms have separate widget keys, so submitting one no longer triggers the other.

### Changed
- Renamed the page folder from `pages/` to `views/`. Streamlit's automatic `pages/` discovery replaced the
  grouped sidebar with a flat list on the first load of a module URL (reproduced in Streamlit 1.68).

## [0.1.0] - Phase 1 (Foundation), in progress

### Added
- Project structure: `siren/` package (database, models, validation, security, services, components),
  `views/` for each module, `scripts/`, `tests/`, `docs/`, `data/`, `assets/`, `.github/`.
- Environment files: `requirements.txt`, `requirements-dev.txt`, `environment.yml`, `pyproject.toml`, `.gitignore`.
- SQLite schema version 1 with all 18 tables from the project brief, foreign keys, CHECK constraints,
  indexes, and timestamps. Repeatable, non-destructive initialization (`scripts/initialize_database.py`).
- Five **proposed** research projects (SIREN-001 to SIREN-005), labeled as untested.
- Command Center: database-derived metrics, project selector, ethics and dataset status, development milestones.
- Settings: version, database location, preferences (researcher name, theme preference, demo mode,
  export path setting), health checks, privacy and ethics information.
- Health checks and terminal report (`scripts/run_health_check.py`); optional tools reported as optional.
- Validation rules (codes, years, integers, DOI normalization, http/https URLs, tags).
- Security helpers (safe file names, path containment, CSV formula protection, SHA-256 and SHA-512).
- Brand theme (dark mode), trident emblem, research integrity notice, footer.
- Placeholder pages for modules scheduled in later phases, each stating its status.
- Test suite: 74 tests across database, validation, security, services, and Streamlit integration.
- GitHub Actions workflow (ruff lint, ruff format check, pytest on Python 3.11 and 3.12).
- Documentation: README, CLAUDE.md, DEVELOPMENT_PLAN.md, ETHICS.md, SECURITY.md, CONTRIBUTING.md,
  installation, user guide, troubleshooting, architecture, database schema (Mermaid ERD), threat model, privacy.

### Known limitations
- Only Command Center and Settings are functional. Other modules are planned.
- Light mode not fully styled. No backup or restore yet. No notebooks yet.
- Not yet tested on macOS, Kali Linux, or Windows.
