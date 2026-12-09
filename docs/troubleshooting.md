# Troubleshooting

Start with the health report. It explains most problems in one screen:

```bash
python scripts/run_health_check.py
```

| Symptom | Likely cause | What to do |
|---|---|---|
| `python: command not found` (macOS/Linux) | Python is installed as `python3` | Use `python3` in place of `python` in every command. |
| `'streamlit' is not recognized` (Windows) or `command not found` | The environment is not active, so the packages are not on the path | Activate the environment again (see installation guide), then run `pip install -r requirements-dev.txt`. |
| `No module named 'siren'` | You are not in the project folder | `cd` into the folder that contains `app.py`. |
| `The virtual environment was not created`, or `ensurepip is not available` (Ubuntu / Kali) | The `python3-venv` package is missing | `sudo apt install python3-venv`, then delete `.venv` and recreate it. |
| `.venv\Scripts\Activate.ps1 cannot be loaded` (Windows) | PowerShell execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| Health check: **Python version** is "Attention" | Python 3.13 or 3.14 is in use | Install Python 3.12 and recreate the environment with it. |
| Health check: **Database file** is "Attention" | The database has not been created | `python scripts/initialize_database.py` |
| Health check: **Schema version** is "Attention" | The database was created by a different version | Back up the file, then run `python scripts/initialize_database.py`. |
| Health check: **SQLite integrity** is not `ok` | The file is damaged | Restore from the most recent backup. Keep the damaged file for inspection. |
| Browser shows "Port 8501 is already in use" | Another app or an old server is running | Stop it with Ctrl + C in its terminal, or run `streamlit run app.py --server.port 8502`. |
| Page is blank or says "Please wait…" for a long time | Browser cache or a stuck session | Refresh the page. If it persists, stop the server and start it again. |
| Changes to a file do not show up | Streamlit caches the page | Press `R` in the browser window, or reload. |
| Tests fail after an update | Dependencies changed | Run `pip install -r requirements-dev.txt` and try again. If it still fails, include the full output in an issue (without private data). |
| `ruff` or `pytest` not found | Dev packages not installed | `pip install -r requirements-dev.txt` |
| Anaconda: `conda env create` fails | Outdated conda or a network block | `conda update conda`, then try again. Or use the standard virtual environment method. |

## Getting help

Open an issue using the bug report template in `.github/ISSUE_TEMPLATE/`. Include the output of the health
check. **Do not** include database contents, participant data, uploaded files, or your local paths if you can
avoid them.
