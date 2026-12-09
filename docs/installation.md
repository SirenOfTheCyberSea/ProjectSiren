# Installation guide

This guide is written for beginners. Every command says what it does. You need **Python 3.11 or 3.12**.
You do **not** need administrator rights to install the project packages, Docker, a GPU, or an internet
connection after installation.

> **Tested status:** the commands were verified on Ubuntu 24.04 (Python 3.12.3).
> The macOS, Kali Linux, and Windows steps are written from the same tools but still need a test on
> those systems. If something differs, see [troubleshooting.md](troubleshooting.md) and please report it.

Choose **one** of the two methods below: **Option A (Anaconda)** or **Option B (standard Python virtual environment)**.

---

## Before you begin: get the project folder

Copy or unzip the `Project-SIREN` folder somewhere easy to find, such as your Documents folder.
Then open a terminal **inside that folder**.

- **macOS:** open Terminal, type `cd ` (with a space), drag the folder into the window, press Enter.
- **Kali / Ubuntu:** right-click the folder and choose *Open in Terminal*.
- **Windows:** open the folder in File Explorer, click the address bar, type `cmd`, press Enter.
  (For PowerShell, hold Shift, right-click in the folder, and choose *Open PowerShell window here*.)

Check that you are in the right place. This should list `app.py` and `requirements.txt`:

```bash
ls            # macOS / Linux
dir           # Windows
```

---

## Option A: Anaconda (or Miniconda)

Use this if you already use Anaconda. It creates a separate environment called `siren`.

> **Tested once, in the development sandbox only.** The environment was built from `environment.yml` and all tests passed.
> It has not been tested on macOS, Windows, or Kali Linux.
>
> **Anaconda Terms of Service:** Anaconda's default channels may ask you to accept its Terms of Service before
> they can be used. Accepting those terms is your decision. The sandbox test avoided them by using only
> `conda-forge`, through a temporary configuration that set `default_channels: []` and `channels: [conda-forge]`.
> If `conda env create` stops on a terms prompt, you can do the same, or use Option B.

**1. Create the environment** (this downloads Python 3.12 and the project packages; it takes a few minutes):

```bash
conda env create -f environment.yml
```

*What it does:* reads `environment.yml`, creates an environment named `siren` with Python 3.12, and installs
everything in `requirements-dev.txt` into it.

**2. Activate the environment:**

```bash
conda activate siren
```

*What it does:* switches your terminal to use the `siren` environment, so `python` and `streamlit` point to
the project's packages. You will see `(siren)` at the start of the prompt.

**3. Create the local database:**

```bash
python scripts/initialize_database.py
```

*What it does:* creates `data/local/siren.sqlite3` with the research tables and the five proposed projects.
Running it again changes nothing that already exists.

Continue to [Starting the app](#starting-the-app).

---

## Option B: Standard Python virtual environment

Use this if you do not use Anaconda. A virtual environment is a private folder (`.venv`) that holds this
project's packages, so they do not affect anything else on your computer.

### macOS (including Apple Silicon)

1. Install Python 3.12 from <https://www.python.org/downloads/> (the macOS installer), or with Homebrew:
   ```bash
   brew install python@3.12
   ```
   *What it does:* installs a supported Python version. Homebrew is optional.

2. Create the virtual environment:
   ```bash
   python3.12 -m venv .venv
   ```
   *What it does:* creates a folder named `.venv` containing a private copy of Python 3.12.

3. Activate it:
   ```bash
   source .venv/bin/activate
   ```
   *What it does:* makes your terminal use the `.venv` Python. You will see `(.venv)` in the prompt.

4. Install the packages:
   ```bash
   pip install -r requirements-dev.txt
   ```
   *What it does:* downloads Streamlit, pandas, Plotly, pytest, and ruff into `.venv` only.

5. Create the database:
   ```bash
   python scripts/initialize_database.py
   ```

### Kali Linux and Ubuntu

1. Check the Python version. Kali and Ubuntu usually ship Python 3.11 or 3.12:
   ```bash
   python3 --version
   ```

2. If the `venv` command is missing, install the operating-system package that provides it. This is a
   system package, not a Python package, and is needed only once:
   ```bash
   sudo apt update && sudo apt install -y python3-venv
   ```
   *What it does:* installs the tool that creates virtual environments. Skip this if step 3 works.

3. Create the virtual environment:
   ```bash
   python3 -m venv .venv
   ```
   *Note:* if `python3 --version` shows 3.13 or newer, install Python 3.12 (for example, with `pyenv`)
   and use `python3.12 -m venv .venv` instead. The project supports 3.11 and 3.12 only.

4. Activate it:
   ```bash
   source .venv/bin/activate
   ```

5. Install the packages and create the database:
   ```bash
   pip install -r requirements-dev.txt
   python scripts/initialize_database.py
   ```

Do **not** use `sudo pip install`. Packages installed with `sudo` go into the system Python and can break
other programs.

### Windows (PowerShell)

1. Install Python 3.12 from <https://www.python.org/downloads/>. On the first screen, tick
   **"Add python.exe to PATH"**.

2. Create the virtual environment:
   ```powershell
   py -3.12 -m venv .venv
   ```
   *What it does:* uses the Python launcher to create `.venv` with Python 3.12.

3. Activate it:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell says scripts are disabled, run this once, then try step 3 again:
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
   *What it does:* allows locally created scripts to run for your user account only.

4. Install the packages and create the database:
   ```powershell
   pip install -r requirements-dev.txt
   python scripts\initialize_database.py
   ```

On **Windows Command Prompt** instead of PowerShell, activate with `.venv\Scripts\activate.bat`.

---

## Starting the app

With the environment active and the terminal in the project folder:

```bash
streamlit run app.py
```

*What it does:* starts a local web server on your computer only. Your browser should open to
<http://localhost:8501>. If it does not, open that address yourself.

## Stopping the app

Click the terminal window and press **Ctrl + C** (on macOS, Ctrl + C as well). The page will stop responding
after that.

## Check the installation

```bash
python scripts/run_health_check.py
```

*What it does:* checks Python, the required packages, the database, and the optional tools. Every
required check should show `PASS`. Optional tools (ExifTool, C2PA) may show "Optional (not installed)". That is
expected for now.

## Run the tests

```bash
python -m pytest -q
```

*What it does:* runs the automated test suite (74 tests at the time of writing). All should pass with
`74 passed`. The tests use a temporary database, so your research data is never touched.

## Next steps

Read [user_guide.md](user_guide.md) for daily use, backups, and updating.
