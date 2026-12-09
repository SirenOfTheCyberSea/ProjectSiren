# Project S.I.R.E.N.

**Social Influence and Relational Exposure Nexus**

A local, offline research platform for forensic cyberpsychology and behavioral security research.
Created by **Shavvon A. Cintron**, *Siren of the Cyber Sea*.

> **Status: Phase 2 (Research MVP) in progress.** Phase 1 is complete apart from clean-machine installs. The
> Mind (publications, theories, CSV import, BibTeX/RIS export), Intel, and Research Journal modules work.
> Lab, Identity, Analytics, Shield, and Reports are planned and show honest "not yet implemented" pages.
> See [Known limitations](#known-limitations) and [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md).

---

## What this project is

Project S.I.R.E.N. studies how trust, attraction, expertise, and digital identity affect security
decisions, and how defenders can design better protections. It is a **research tool**, not a
clinical instrument, not a social engineering toolkit, and not an individual risk assessment.

It is designed for:

- organizing academic cyberpsychology literature with clear evidence labels,
- documenting publicly reported threat cases without inventing details,
- planning ethical behavioral studies (it never recruits or contacts anyone),
- running statistics on synthetic data and, later, properly consented data,
- inspecting digital media evidence locally,
- writing defensive recommendations and research reports.

**What it will never do:** score individuals for manipulation susceptibility, profile real people,
scrape dating or social media, generate persuasive messages aimed at real people, collect
credentials, or send data anywhere. See [ETHICS.md](ETHICS.md).

## Research integrity

Every record is labeled as one of: *established* theory, *peer-reviewed* finding, *documented*
threat intelligence, researcher *interpretation*, *proposed* hypothesis, *synthetic* demonstration,
or *empirical* result. The five research projects in the starter database are **proposed**, not
tested. Citations are never marked verified automatically.

---

## Modules

| Module | Status | Purpose |
|---|---|---|
| Command Center | **Working** | Homepage with database-derived metrics and project selection |
| Settings | **Working** (partial) | Version, database location, preferences, health checks, privacy notes |
| SIREN Mind | **Working** (Phase 2); CSV import and BibTeX/RIS export included | Publications, theory library, citation exports |
| SIREN Intel | **Working** (Phase 2) | Documented case database with ATT&CK mappings |
| SIREN Lab | Planned (Phase 3) | Protocol builder and synthetic data generator |
| SIREN Analytics | Planned (Phase 3) | Import, validation, statistics, charts |
| SIREN Identity | Planned (Phase 4) | Local digital media evidence inspection |
| SIREN Shield | Planned (Phase 5) | Defensive controls and the proposed S.I.R.E.N. framework |
| SIREN Reports | Planned (Phase 5) | Research report exports |
| Research Journal | **Working** (Phase 2) | Notes, tasks, due dates, milestones (Markdown export not yet built) |

---

## Quick start (beginner-friendly)

You need **Python 3.11 or 3.12** and a terminal. Full instructions for macOS, Kali/Ubuntu, and Windows,
with both Anaconda and plain virtual environments, are in **[docs/installation.md](docs/installation.md)**.

The short version, after you have Python installed and have opened a terminal in the project folder:

```bash
# 1. Create a private environment for this project (only affects this folder)
python3.12 -m venv .venv

# 2. Turn the environment on
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows (PowerShell: .venv\Scripts\Activate.ps1)

# 3. Install the packages the app needs
pip install -r requirements-dev.txt

# 4. Create the local database (safe to repeat)
python scripts/initialize_database.py

# 5. Start the app, then open http://localhost:8501 in your browser
streamlit run app.py
```

Stop the app with **Ctrl + C** in the terminal. Full day-to-day instructions (starting, stopping,
backups, updates, tests, notebooks) are in **[docs/user_guide.md](docs/user_guide.md)**.

Check your installation at any time:

```bash
python scripts/run_health_check.py
```

## Running the tests

```bash
python -m pytest -q          # all tests
ruff check .                 # linting
```

## Repository layout

```
app.py                 Entry point and navigation (streamlit run app.py)
views/                 One file per module (Streamlit pages; named views/, see CLAUDE.md)
siren/                 Business logic and database code (no UI imports except components/)
  database/            Schema, connections, initialization, starter data
  models/              Controlled vocabularies (allowed values)
  validation/          Input validation rules
  security/            Safe file names, path containment, hashing, CSV escaping
  services/            Metrics, settings, projects, health checks, roadmap
  components/          Theme, sidebar, footer, reusable Streamlit pieces
scripts/               Command-line helpers (initialize database, health check)
tests/                 Unit and integration tests
assets/                Logo and images
data/                  Local data folders (see data/README.md; data/local is private)
docs/                  User, installation, architecture, and schema documentation
.streamlit/config.toml Local-only server settings and dark theme
```

## Documentation

- [Installation](docs/installation.md) · [User guide](docs/user_guide.md) · [Troubleshooting](docs/troubleshooting.md)
- [Architecture](docs/architecture.md) · [Database schema](docs/database_schema.md)
- [Ethics](ETHICS.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)
- [Development plan](DEVELOPMENT_PLAN.md) · [Changelog](CHANGELOG.md) · [CLAUDE.md](CLAUDE.md) (project conventions)

## Known limitations

- Working: Command Center, Settings, SIREN Mind (publications, theories, CSV import, BibTeX/RIS export), SIREN Intel,
  and the Research Journal. Lab, Identity, Analytics, Shield, and Reports are placeholders.
- Not built yet: JSON import, Obsidian-compatible Markdown export, and verified foundational references
  (the seeded references have not been checked against sources).
- Light mode is not fully styled yet; the dark theme is the supported theme.
- No backup/restore button yet; see the manual backup steps in the user guide.
- No Jupyter notebooks yet (planned for Phase 3).
- Single-user, local-only application. It is not a multiuser platform and has no authentication.
- Installation has been tested on Ubuntu 24.04 with Python 3.12. The macOS, Kali Linux, and Windows
  instructions use the same packages but have not yet been verified on those systems.

## Author and attribution

Created by **Shavvon A. Cintron** under the **Siren of the Cyber Sea** brand.
Project S.I.R.E.N. is an independent research initiative. The software does not provide ethics
approval, and it is not endorsed by NIST, MITRE, CIS, or any other organization named in the framework
mappings.

## License

Released under the **MIT License** (see [LICENSE](LICENSE)). The license permits reuse, but it does not
permit uses that breach the research ethics commitments in [ETHICS.md](ETHICS.md); those rules are stated,
not enforced by the license.

---

*Project S.I.R.E.N. | Siren of the Cyber Sea*
*Forensic Cyberpsychology and Behavioral Security Research*
*Created by Shavvon A. Cintron*
