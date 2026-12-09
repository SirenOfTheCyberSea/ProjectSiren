# User guide

This guide describes what works **today** (Phase 1). Each module's planned features are listed on its own
page inside the app, and in [DEVELOPMENT_PLAN.md](../DEVELOPMENT_PLAN.md).

## The layout

- **Sidebar (left):** navigation grouped into *Overview*, *Research*, *Threat intelligence*,
  *Analysis and evidence*, and *System*. Collapse the sidebar with the arrow at its top-left corner
  to get more room.
- **Research integrity notice:** the red box at the top of each page. It is a reminder, not decoration.
- **Footer:** the project and author attribution at the bottom of each page.

## Command Center (what works now)

1. **Choose an active project.** The drop-down lists SIREN-001 to SIREN-005. The choice is saved on
   this computer and remembered next time. The five projects are proposed hypotheses, not tested results.
2. **Read the research inventory.** Every card is a count from the local database. A zero means nothing
   has been added yet. The numbers are never estimated.
3. **Task completion.** Shows an empty-state message until research tasks exist (Phase 2).
4. **Ethics and dataset status.** Shows protocol counts by ethics status. The software does not approve studies.
5. **Development milestones.** Shows the actual status of each phase.
6. **Quick navigation.** Links to some module pages.

## Settings (what works now)

- **Database location:** shows where your database is stored. Keep this file private.
- **Active project:** same choice as on the Command Center.
- **Researcher name:** optional, stored locally only.
- **Theme preference:** dark is supported. The light setting is saved for when light mode is built.
- **Synthetic demonstration mode:** on by default. Keep it on while learning.
- **Include local file paths in exports:** off by default. Exports will not show your computer's folder names.
- **Health checks:** same checks as `scripts/run_health_check.py`.

Click **Save preferences** after changing any preference. Settings are not saved until you press the button.

## SIREN Mind: publication library (working)

- **Library tab:** search title, authors, findings, and tags. Filter by year range (`2015-2024`), category,
  and verification status. Open a record to read it, edit it, or delete it.
- **Add publication tab:** enter only sources you have actually read or checked. Leave verification as
  *requires verification* until you have confirmed the details yourself.
- **Export tab:** download the whole library as CSV or JSON. Exports include researcher notes, so review them
  before sharing.
- **Duplicates:** a DOI can appear only once. If you try to add one that exists, the app names the existing record.
- **Deleting** asks you to tick a confirmation box first. Deletion is permanent, so back up first.

Theory library, BibTeX and RIS export, and import are not built yet.

## Module pages (planned)

SIREN Intel, Lab, Identity, Analytics, Shield, Reports, and Research Journal currently show a
notice that they are planned. They do not store or calculate anything yet. Do not rely on them for research.

## Backing up your database

Make a backup before updating the app, and periodically while you work. The safest method uses SQLite's
own backup function, which is correct even while the app is running.

From the project folder with the environment active:

```bash
python -c "import sqlite3, datetime, os; os.makedirs('backups', exist_ok=True); src = sqlite3.connect('data/local/siren.sqlite3'); dst = sqlite3.connect(f'backups/siren-{datetime.date.today()}.sqlite3'); src.backup(dst); dst.close(); src.close(); print('backup written')"
```

*What it does:* creates the `backups/` folder if needed, then copies the whole database into it with
today's date in the file name. The copy is taken with SQLite's backup function, so it is consistent even if
the app is running. Backups contain research data, so keep them private and never commit them.

**Restoring:** stop the app (Ctrl + C), copy a backup over `data/local/siren.sqlite3`, and start the app
again. Keep a copy of the file you are replacing until you confirm the restore worked.

## Updating the application safely

1. Make a backup (see above).
2. Stop the app with Ctrl + C.
3. Replace the project files with the new version. **Do not delete** `data/local/`.
4. Activate the environment, then run:
   ```bash
   pip install -r requirements-dev.txt
   python scripts/initialize_database.py
   python -m pytest -q
   ```
   The initializer applies any new database changes without deleting existing records.
5. Start the app again.

## Running Jupyter Notebook

Notebooks are planned for Phase 3 (`notebooks/` folder). Jupyter is not in the requirements yet, so
there is nothing to open today.

## Privacy reminders

- Your database is local. The app makes no network calls.
- Do not enter names, contact details, or any information about people you have not agreed to study.
- Do not upload participant data into this application until the Analytics import rules exist and you
  have ethics approval from an independent body.
