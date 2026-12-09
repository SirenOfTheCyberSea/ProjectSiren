"""SIREN Settings: version, database location, preferences, health checks, privacy information."""

from __future__ import annotations

import streamlit as st

from siren.components.layout import apply_theme, render_integrity_notice
from siren.config import load_config
from siren.services.health import run_all_checks
from siren.services.projects import list_projects
from siren.services.settings import (
    get_active_project_code,
    get_setting,
    set_active_project_code,
    set_setting,
    set_theme,
)
from siren.validation.validators import ValidationError

config = load_config()
apply_theme()

st.title("Settings")
render_integrity_notice()

# --- About this installation ---------------------------------------------------
st.subheader("Application")
st.write(f"**Version:** {config.version}")
st.write("**Database location:**")
st.code(str(config.db_path), language="text")
st.caption(
    "Keep this file private. Exports and reports do not include this path unless you turn on "
    "'export local paths' below (off by default)."
)

# --- Active project -----------------------------------------------------------------
st.subheader("Research preferences")
projects = list_projects(config.db_path)
codes = [p.project_code for p in projects]
current_code = get_active_project_code(config.db_path)
chosen = st.selectbox(
    "Active research project",
    options=codes,
    index=codes.index(current_code) if current_code in codes else 0,
)
if st.button("Save active project"):
    try:
        set_active_project_code(config.db_path, chosen)
        st.success(f"Active project set to {chosen}.")
    except ValidationError as error:
        st.error(str(error))

with st.form("preferences"):
    name = st.text_input(
        "Researcher name (shown on reports)",
        value=get_setting(config.db_path, "researcher_name"),
        max_chars=120,
        help="Optional. Stored only on this computer.",
    )
    theme = st.radio(
        "Theme preference",
        options=["dark", "light"],
        index=0 if get_setting(config.db_path, "theme", "dark") == "dark" else 1,
        horizontal=True,
        help="Dark is the supported theme. Light mode is planned and not yet fully styled; "
        "the preference is saved for when it is.",
    )
    demo_mode = st.toggle(
        "Synthetic demonstration mode",
        value=get_setting(config.db_path, "synthetic_demo_mode", "on") == "on",
        help="Labels demonstration screens and synthetic data. Keep this on while learning.",
    )
    export_paths = st.toggle(
        "Include local file paths in exports",
        value=get_setting(config.db_path, "export_include_local_paths", "off") == "on",
        help="Off by default to protect privacy.",
    )
    saved = st.form_submit_button("Save preferences")

if saved:
    try:
        set_setting(config.db_path, "researcher_name", name.strip())
        set_theme(config.db_path, theme)
        set_setting(config.db_path, "synthetic_demo_mode", "on" if demo_mode else "off")
        set_setting(config.db_path, "export_include_local_paths", "on" if export_paths else "off")
        st.success("Preferences saved.")
    except ValidationError as error:
        st.error(str(error))

# --- Health and dependencies ------------------------------------------------------
st.subheader("Health checks and dependencies")
checks = run_all_checks(config.db_path)
st.table(
    {
        "Check": [c.name for c in checks],
        "Result": [c.status_label for c in checks],
        "Detail": [c.detail for c in checks],
    }
)
st.caption("Optional tools are informational. Their absence never causes a failure.")

# --- Planned features -------------------------------------------------------------------
st.subheader("Backup and restore")
st.info(
    "Planned for Phase 5. Until then, see docs/user_guide.md for how to copy the database "
    "file safely while the app is closed."
)

# --- Privacy and ethics -------------------------------------------------------------------
st.subheader("Privacy information")
st.markdown(
    "- Project S.I.R.E.N. runs locally. It makes no network calls and sends no telemetry.\n"
    "- Your research database is stored only on this computer, in `data/local/` by default.\n"
    "- Synthetic demonstration data and any empirical data are kept separate.\n"
    "- Uploaded files are never executed or transmitted (Phase 4)."
)
st.subheader("Research ethics documentation")
st.markdown(
    "See `ETHICS.md` in the project folder. Software cannot provide ethics approval. "
    "Human-subjects research needs review by an independent ethics body."
)
