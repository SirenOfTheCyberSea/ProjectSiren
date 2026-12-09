"""SIREN Command Center: the homepage. Every number comes from the database."""

from __future__ import annotations

import streamlit as st

from siren.components.layout import (
    apply_theme,
    render_empty_state,
    render_integrity_notice,
    render_metric_card,
)
from siren.config import load_config
from siren.services.metrics import collect_command_center_metrics
from siren.services.projects import get_project, list_projects
from siren.services.roadmap import ROADMAP, STATUS_LABELS
from siren.services.settings import get_active_project_code, set_active_project_code
from siren.validation.validators import ValidationError

config = load_config()
apply_theme()

st.title("Command Center")
render_integrity_notice()

# --- Active research project -------------------------------------------------
projects = list_projects(config.db_path)
st.subheader("Active research project")
codes = [p.project_code for p in projects]
current = get_active_project_code(config.db_path)
selected = st.selectbox(
    "Select the project you are working on",
    options=codes,
    index=codes.index(current) if current in codes else 0,
    format_func=lambda code: f"{code}: {get_project(config.db_path, code).title}",
    help="Your selection is saved locally and used across modules.",
)
if selected != current:
    try:
        set_active_project_code(config.db_path, selected)
        st.rerun()
    except ValidationError as error:
        st.error(str(error))

project = get_project(config.db_path, selected)
if project is not None:
    st.markdown(f"**{project.project_code}: {project.title}** · status: `{project.status}`")
    st.caption(project.label)
    st.write(project.description)

st.divider()

# --- Metric cards ------------------------------------------------------------
metrics = collect_command_center_metrics(config.db_path)
st.subheader("Research inventory")
st.caption("Counts are read from the local database. Zero means no records have been added yet.")

row1 = st.columns(4)
cards_row1 = [
    ("Academic papers cataloged", metrics.publications, "Research publication records"),
    ("Psychological theories", metrics.theories, "Theory library entries"),
    ("Threat intelligence cases", metrics.threat_cases, "Documented case records"),
    ("Research protocols", metrics.protocols, "Study protocol drafts"),
]
for column, (label, value, hint) in zip(row1, cards_row1, strict=True):
    with column:
        render_metric_card(label, value, hint)

row2 = st.columns(4)
cards_row2 = [
    ("Synthetic datasets", metrics.synthetic_datasets, "Simulation-only, labeled synthetic"),
    ("Imported research datasets", metrics.imported_datasets, "Public, anonymized, or unverified"),
    ("Completed analyses", metrics.analysis_runs, "Saved analysis runs"),
    ("Defensive controls", metrics.defensive_controls, "SIREN Shield controls"),
]
for column, (label, value, hint) in zip(row2, cards_row2, strict=True):
    with column:
        render_metric_card(label, value, hint)

st.markdown("#### Research task completion")
if metrics.tasks_total == 0:
    render_empty_state(
        "No research tasks have been added yet, so completion cannot be calculated.",
        "Task tracking arrives with SIREN Research Journal (Phase 2).",
    )
else:
    st.progress(
        metrics.completion_percent / 100.0,
        text=f"{metrics.tasks_completed} of {metrics.tasks_total} tasks done ({metrics.completion_percent}%)",
    )

# --- Ethics and dataset status -------------------------------------------------
left, right = st.columns(2)
with left:
    st.markdown("#### Research ethics status")
    if metrics.protocols == 0:
        render_empty_state(
            "No study protocols are recorded. A protocol must go through external ethics review "
            "before any recruitment.",
            "Protocol builder arrives in SIREN Lab (Phase 3).",
        )
    else:
        for status, count in metrics.protocols_by_ethics_status.items():
            st.write(f"- `{status}`: {count}")
    st.caption("This software does not provide ethics approval.")

with right:
    st.markdown("#### Dataset status")
    st.write(f"- Synthetic (simulation-only): **{metrics.synthetic_datasets}**")
    st.write(f"- Imported research data: **{metrics.imported_datasets}**")
    st.caption("Synthetic and empirical data are stored and labeled separately.")

# --- Activity and tasks ----------------------------------------------------------
left, right = st.columns(2)
with left:
    st.markdown("#### Recent research activity")
    if metrics.notes == 0 and metrics.reports == 0:
        render_empty_state(
            "No journal notes or reports exist yet.", "Add a note in SIREN Research Journal (Phase 2)."
        )
    else:
        st.write(f"Journal notes: {metrics.notes} · Reports generated: {metrics.reports}")

with right:
    st.markdown("#### Upcoming research tasks")
    render_empty_state("No upcoming tasks.", "Tasks with due dates will appear here.")

# --- Milestones and quick navigation -----------------------------------------------
st.markdown("#### Development milestones")
st.table(
    {
        "Phase": [phase for phase, _, _ in ROADMAP],
        "Scope": [scope for _, scope, _ in ROADMAP],
        "Status": [STATUS_LABELS[status] for _, _, status in ROADMAP],
    }
)

st.markdown("#### Quick navigation")
nav_cols = st.columns(4)
links = [
    ("views/01_Mind.py", "SIREN Mind"),
    ("views/02_Intel.py", "SIREN Intel"),
    ("views/03_Lab.py", "SIREN Lab"),
    ("views/09_Settings.py", "Settings"),
]
for column, (path, label) in zip(nav_cols, links, strict=True):
    with column:
        st.page_link(path, label=label)
