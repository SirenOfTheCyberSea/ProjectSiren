# Project S.I.R.E.N. development plan and checklist

Resume from the first unchecked item. Check an item only when its code exists **and** its tests pass.

Legend: `[x]` done and tested · `[ ]` not done · `[~]` partly done (note says what is missing)

## Environment and decisions made before coding

- [x] Inspected working directory: it was empty and not a git repository. The project was created as `Project-SIREN/`.
- [x] Environment: Python 3.12.3 venv in `.venv/` (project-local). No system or global packages changed.
- [x] Dependency decisions: Streamlit, pandas, Plotly (runtime); pytest, ruff (dev). Chosen because they
      serve Phase 1–3 directly. SQLite and hashlib come from the standard library.
- [x] Architecture plan: see `docs/architecture.md`.
- [x] Database schema defined for all 18 tables in the brief: see `docs/database_schema.md`.
- [x] Security, privacy, and research-integrity risks identified: see `docs/threat_model.md`.

## Phase 1: Foundation

- [x] Repository structure (`siren/`, `views/`, `scripts/`, `tests/`, `docs/`, `data/`, `assets/`, `.github/`)
- [x] Environment configuration: `requirements.txt`, `requirements-dev.txt`, `environment.yml`, `pyproject.toml`, `.gitignore`
- [x] Database initialization: schema v1, migrations, repeatable and non-destructive (`scripts/initialize_database.py`)
- [x] Seeded starter data: five *proposed* research projects; default settings. No fabricated evidence.
- [x] Shared interface: sidebar navigation (collapsible), research integrity notice, footer
- [x] Branding: brand palette, dark theme, trident emblem (`assets/siren_trident.svg`)
- [x] Command Center with database-derived metrics, project selector, ethics and dataset status, milestones
- [x] Settings page: version, database location, preferences, health checks, privacy and ethics notes
- [x] Health checks and command-line health report (`scripts/run_health_check.py`)
- [x] Initial tests: 74 passing (database, validation, security, services, Streamlit integration)
- [x] Lint clean (`ruff check .`) and format clean (`ruff format --check .`)
- [x] GitHub Actions workflow for lint and tests (`.github/workflows/ci.yml`); not yet run on GitHub
- [x] Installation documentation (`docs/installation.md`)
- [x] Screenshot check of Command Center and Settings (headless browser, no errors)
- [ ] Clean-machine installation test on macOS, Kali Linux, Windows (not possible in this sandbox)
- [ ] Anaconda (`environment.yml`) install test (not yet run)
- [x] `LICENSE` file: MIT License added

## Phase 2: Research MVP (in progress)

- [x] SIREN Mind: publication CRUD, DOI duplicate detection, search, filters, tags, reading status (tests: `tests/unit/test_publications.py`)
- [x] SIREN Mind: CSV and JSON export with formula-injection protection
- [x] SIREN Mind: psychological theory library with edit, delete, publication links, and evidence-status labels; project concepts are labeled as not established theory (tests: `tests/unit/test_theories.py`, `tests/integration/test_mind_theories.py`)
- [x] SIREN Mind: 17 starter theories seeded (THY-001 to THY-017), all marked requires verification
- [x] SIREN Mind: CSV import with preview, row-level refusals, forced "requires verification", and confirmed commit (tests: `tests/unit/test_publication_import.py`)
- [ ] SIREN Mind: JSON import (not built; CSV import only)
- [x] SIREN Mind: BibTeX and RIS export with escaping, duplicate-key suffixes, and verification notes (tests: `tests/unit/test_citations.py`)
- [~] SIREN Mind: foundational references. Seven starter references (REF-001 to REF-007) are seeded from memory and are **not yet checked against sources**. All are marked requires verification. Check each DOI, page range, and venue before marking any as verified.
- [x] SIREN Intel: case CRUD with the controlled vocabularies, category and evidence filters, and substring search (`intel.py`, `views/02_Intel.py`). Search is a substring match, not a full-text index. Tests: `tests/unit/test_intel.py`.
- [~] SIREN Intel: ATT&CK mappings work (documented requires an evidence note; otherwise proposed). The reference list holds five technique labels only, so check each against the MITRE ATT&CK site before relying on it.
- [x] SIREN Intel: four placeholder records (PH-002 to PH-005) with no details, excluded from case counts. The PH-001 placeholder titled with a personal name was removed at the owner's request; existing databases lose it only if it is unchanged (tests: `tests/unit/test_seed_removal.py`).
- [x] SIREN Research Journal: tasks with status, priority, due dates, and milestones; notes with types, tags, and search (`journal.py`, `views/08_Research_Journal.py`)
- [ ] SIREN Research Journal: Obsidian-compatible Markdown export (not built)
- [x] SIREN Research Journal: starter roadmap seeded as seven open tasks; no task is pre-completed (test: `tests/unit/test_database.py`)
- [~] Tests for each CRUD path, input validation, export sanitization, and the research workflow. Services have unit tests for every Phase 2 module. Integration tests cover the Mind add form and the Theories, Journal, and Intel add paths, plus page loads. Edit, delete, and link buttons in the UI are covered only at service level.

## Phase 3: Behavioral research and analytics

- [ ] SIREN Lab: study protocol builder (all fields in the brief)
- [ ] SIREN Lab: research ethics checklist that gates "ready for recruitment" (no ethics claim)
- [ ] Synthetic dataset generator: seeded, configurable size and groups, validated ranges, missing values, metadata, simulation flag
- [ ] Data quality validation and cleaning *previews* (never silent changes)
- [ ] SIREN Analytics: CSV / JSON / SQLite import with provenance and researcher confirmation
- [ ] Descriptive statistics with known-value tests
- [ ] Statistical tests: chi-square, Fisher exact, Mann-Whitney U, Kruskal-Wallis, Spearman, Pearson, t-test, linear and logistic regression. Each with assumptions and warnings.
- [ ] Multiple-comparison adjustment
- [ ] Charts (bar, histogram, box, scatter, heatmap, CI, missing-data), watermarked when synthetic
- [ ] Small-group suppression in empirical exports
- [ ] Jupyter notebooks (5) that run on synthetic data only
- [ ] Reproducibility documentation

## Phase 4: Technical evidence laboratory

- [ ] SIREN Identity: local upload with type, size, and extension checks
- [ ] SHA-256 (default) and SHA-512 hashing with known-vector tests
- [ ] Image dimensions and EXIF extraction (Pillow); location hidden by default
- [ ] File comparison (original vs modified)
- [ ] Synthetic evidence library (generated, nonhuman images)
- [ ] Optional C2PA inspection that reports "tool not available" when missing
- [ ] JSON evidence report separating observed facts from conclusions
- [ ] Security tests: oversized files, wrong types, traversal names, no execution

## Phase 5: Defense and reporting

- [ ] SIREN Shield: control library, S-I-R-E-N framework (labeled proposed), checklists
- [ ] Framework mappings only where verified (NIST CSF, SP 800-53, D3FEND, CIS)
- [ ] SIREN Reports: eleven report types, Markdown / CSV / JSON / HTML export, "not completed" markers
- [ ] Backup and restore with confirmation before destructive actions
- [ ] Conference demonstration workflow (`docs/conference_demo.md`), reproducible offline
- [ ] `docs/user_guide.md`, `docs/developer_guide.md`, `docs/privacy.md`, `docs/troubleshooting.md` completed for all modules

## Phase 6: Release preparation

- [ ] Security review (see `docs/threat_model.md` residual risks)
- [ ] Research ethics documentation review
- [ ] Data separation review
- [ ] Independent check of statistical calculations
- [ ] Clean installation from scratch on each supported platform
- [ ] Usability review
- [ ] README screenshots from the running app
- [ ] CHANGELOG finalized; remaining limitations documented
- [ ] Local release prepared (not pushed to GitHub without the owner's permission)

## Known risks (summary)

See `docs/threat_model.md` for detail. Highest priority:

1. Accidental publication of participant-level data → separate folders, export filters, gitignore.
2. Presenting proposed concepts or unverified citations as established → labels and verification status.
3. Software mistaken for ethics approval → notices in the UI and in ETHICS.md.
4. Unsafe uploads → Phase 4 size/type checks, no execution, no transmission.
