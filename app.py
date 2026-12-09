"""Project S.I.R.E.N. entry point.

Run with:  streamlit run app.py

This file only sets up the page frame and navigation. Each module lives in
``views/`` and uses ``siren/`` for business logic and database access.
"""

from __future__ import annotations

import streamlit as st

from siren.components.layout import apply_theme, render_footer, render_sidebar
from siren.config import load_config
from siren.database.initialize import initialize_database
from siren.services.settings import get_active_project_code

st.set_page_config(
    page_title="Project S.I.R.E.N.",
    page_icon="🔱",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def _ensure_database(db_path_text: str) -> dict[str, int]:
    """Create or upgrade the database once per server process. Safe to repeat."""
    from pathlib import Path

    return initialize_database(Path(db_path_text))


config = load_config()
_ensure_database(str(config.db_path))
active_code = get_active_project_code(config.db_path)

apply_theme()
render_sidebar(config, active_code)

PAGES = {
    "Overview": [
        st.Page(
            "views/00_Command_Center.py",
            title="Command Center",
            icon=":material/dashboard:",
            default=True,
        ),
    ],
    "Research": [
        st.Page("views/01_Mind.py", title="SIREN Mind", icon=":material/psychology:"),
        st.Page("views/03_Lab.py", title="SIREN Lab", icon=":material/science:"),
        st.Page("views/08_Research_Journal.py", title="Research Journal", icon=":material/edit_note:"),
    ],
    "Threat intelligence": [
        st.Page("views/02_Intel.py", title="SIREN Intel", icon=":material/travel_explore:"),
        st.Page("views/06_Shield.py", title="SIREN Shield", icon=":material/shield:"),
    ],
    "Analysis and evidence": [
        st.Page("views/05_Analytics.py", title="SIREN Analytics", icon=":material/monitoring:"),
        st.Page("views/04_Identity.py", title="SIREN Identity", icon=":material/fingerprint:"),
        st.Page("views/07_Reports.py", title="SIREN Reports", icon=":material/summarize:"),
    ],
    "System": [
        st.Page("views/09_Settings.py", title="Settings", icon=":material/settings:"),
    ],
}

navigation = st.navigation(PAGES)
navigation.run()

render_footer()
