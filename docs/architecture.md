# Architecture

## Layers

```
┌───────────────────────────────────────────────────────────────┐
│ UI (Streamlit)        app.py · views/ · siren/components/     │
│   Shows data, collects input, never runs SQL directly          │
├───────────────────────────────────────────────────────────────┤
│ Services (business logic)     siren/services/                  │
│   Metrics · settings · projects · health · roadmap            │
│   Plain Python, no Streamlit imports (testable without a UI)  │
├───────────────────────────────────────────────────────────────┤
│ Validation & security      siren/validation/ · siren/security/ │
│   Input rules · safe file names · path containment · hashing  │
├───────────────────────────────────────────────────────────────┤
│ Database                   siren/database/ · siren/models/     │
│   Schema · connections · initialization · seed · vocabularies  │
├───────────────────────────────────────────────────────────────┤
│ Local storage              data/local/siren.sqlite3 (SQLite)   │
└───────────────────────────────────────────────────────────────┘
```

Rules that keep the layers honest:

- Only `views/`, `app.py`, and `siren/components/` import Streamlit.
- Only `siren/database/` and `siren/services/` open database connections.
- Validation happens before data reaches the database.

## Request flow (Command Center example)

1. `streamlit run app.py` starts the server.
2. `app.py` calls `initialize_database` once per process (cached). This is idempotent.
3. `app.py` builds the navigation and runs the selected page.
4. The page calls `collect_command_center_metrics(db_path)` and `list_projects(db_path)`.
5. Services open a connection, run parameterized SQL, and return dataclasses.
6. The page renders metric cards and tables. Empty states explain missing data.

## Configuration

`siren/config.py` resolves the project root and default paths. The only environment variable is
`SIREN_DB_PATH`, which the tests use to point at a temporary database.

## Application structure decisions

| Decision | Reason |
|---|---|
| `st.navigation` with an explicit page list (in `app.py`) instead of automatic `views/` discovery | Sections, icons, and titles are controlled in one place. Automatic discovery would sort pages by filename and show the file names. |
| Page folder named `views/`, not `pages/` | Streamlit's automatic `pages/` discovery overrides `st.navigation` on a first load of a module URL, giving a flat, wrong sidebar. Reproduced in Streamlit 1.68. |
| Command Center in `views/00_Command_Center.py` | Every module uses the same pattern. `app.py` stays a router. This is a deliberate deviation from the brief's layout, which put the homepage in `app.py`. |
| Single SQLite file | Simple to back up, no server, works offline and on Windows, macOS, and Linux. |
| Plain SQL, not an ORM | Readable for a learner, and the schema is auditable. SQLAlchemy can be added later if the query layer grows. |
| Pandas and Plotly only in analytics code | Keeps the Phase 1 install light. |
| Dark theme in `config.toml` | Streamlit applies the base theme before the app runs. Light mode needs a fuller theme pass. |
| Optional tools as "Optional" not "Fail" | Missing ExifTool or C2PA must never look like a verification result. |

## Folder map

See the README "Repository layout" section. Planned additions for later phases: `siren/analytics/`,
`siren/identity/`, `siren/reporting/`, `notebooks/`, `research/`, and the remaining `docs/` pages.
