"""SIREN Research Journal: tasks, due dates, milestones, and research notes (Phase 2).

The starter roadmap lists open tasks only. Nothing is marked complete for you.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from siren.components.layout import apply_theme, render_empty_state, render_integrity_notice
from siren.config import load_config
from siren.models import vocabulary as v
from siren.services import journal
from siren.validation.validators import ValidationError

config = load_config()
apply_theme()

st.title("SIREN Research Journal")
render_integrity_notice()
st.caption(
    "Tasks and notes are yours. Nothing here is pre-completed, and the starter roadmap only lists open work."
)

TASK_STATUS_LABELS = {
    "todo": "To do",
    "in_progress": "In progress",
    "blocked": "Blocked",
    "done": "Done",
    "cancelled": "Cancelled",
}
PRIORITY_LABELS = {"low": "Low", "medium": "Medium", "high": "High", "critical": "Critical"}


def _label(value: str) -> str:
    return value.replace("_", " ").capitalize()


def _defaults(record: dict | None) -> dict[str, str]:
    """Convert a stored record to text values for form fields."""
    if record is None:
        return {}
    return {key: "" if record.get(key) is None else str(record.get(key)) for key in record}


def _task_form(key_prefix: str, defaults: dict[str, str]) -> dict[str, str] | None:
    """Draw the task form. Returns the submitted raw values, or None when not submitted."""
    with st.form(f"{key_prefix}_form", clear_on_submit=False):
        title = st.text_input(
            "Task title *", value=defaults.get("title", ""), max_chars=200, key=f"{key_prefix}_title"
        )
        description = st.text_area(
            "Description", value=defaults.get("description", ""), height=80, key=f"{key_prefix}_desc"
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            status_options = list(v.TASK_STATUSES)
            status = st.selectbox(
                "Status",
                status_options,
                index=status_options.index(defaults.get("status", "todo")),
                format_func=lambda s: TASK_STATUS_LABELS.get(s, s),
                key=f"{key_prefix}_status",
            )
        with c2:
            priority_options = list(v.TASK_PRIORITIES)
            priority = st.selectbox(
                "Priority",
                priority_options,
                index=priority_options.index(defaults.get("priority", "medium")),
                format_func=lambda p: PRIORITY_LABELS.get(p, p),
                key=f"{key_prefix}_priority",
            )
        with c3:
            due = st.text_input(
                "Due date",
                value=defaults.get("due_date", ""),
                placeholder="YYYY-MM-DD",
                key=f"{key_prefix}_due",
            )
        milestone = st.text_input(
            "Milestone",
            value=defaults.get("milestone", ""),
            max_chars=120,
            help="Group related tasks, for example: Starter roadmap.",
            key=f"{key_prefix}_milestone",
        )
        submitted = st.form_submit_button("Save task", type="primary", key=f"{key_prefix}_submit")

    if not submitted:
        return None
    return {
        "title": title,
        "description": description,
        "status": status,
        "priority": priority,
        "due_date": due,
        "milestone": milestone,
    }


def _note_form(key_prefix: str, defaults: dict[str, str]) -> dict[str, str] | None:
    """Draw the note form. Returns the submitted raw values, or None when not submitted."""
    with st.form(f"{key_prefix}_form", clear_on_submit=False):
        title = st.text_input(
            "Note title *", value=defaults.get("title", ""), max_chars=200, key=f"{key_prefix}_title"
        )
        note_options = list(v.NOTE_TYPES)
        note_type = st.selectbox(
            "Note type",
            note_options,
            index=note_options.index(defaults.get("note_type", "daily_note")),
            format_func=_label,
            key=f"{key_prefix}_type",
        )
        tags = st.text_input(
            "Tags",
            value=defaults.get("tags", "") or "",
            help="Comma-separated, for example: trust, pilot.",
            key=f"{key_prefix}_tags",
        )
        body = st.text_area(
            "Body", value=defaults.get("body", "") or "", height=200, key=f"{key_prefix}_body"
        )
        submitted = st.form_submit_button("Save note", type="primary", key=f"{key_prefix}_submit")

    if not submitted:
        return None
    return {"title": title, "note_type": note_type, "tags": tags, "body": body}


tab_tasks, tab_notes = st.tabs(["Tasks", "Notes"])

# --- Tasks -------------------------------------------------------------------------
with tab_tasks:
    summary = journal.task_summary(config.db_path)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tasks", summary["total"])
    m2.metric("Open", summary["open"])
    m3.metric("Done", summary["done"])
    m4.metric("Overdue", summary["overdue"], help="Open tasks whose due date has passed.")

    all_tasks = journal.list_tasks(config.db_path)
    milestones = sorted({t["milestone"] for t in all_tasks if t["milestone"]})
    f1, f2 = st.columns(2)
    with f1:
        status_filter = st.selectbox(
            "Status",
            ["(any)", *v.TASK_STATUSES],
            format_func=lambda s: "(any)" if s == "(any)" else TASK_STATUS_LABELS[s],
            key="journal_status",
        )
    with f2:
        milestone_filter = st.selectbox("Milestone", ["(any)", *milestones], key="journal_milestone")

    tasks = journal.list_tasks(
        config.db_path,
        status="" if status_filter == "(any)" else status_filter,
        milestone="" if milestone_filter == "(any)" else milestone_filter,
    )

    st.caption(f"{len(tasks)} task(s) shown.")
    if not tasks:
        if all_tasks:
            render_empty_state("No tasks match these filters.", "Clear a filter to see more tasks.")
        else:
            render_empty_state("No tasks yet.", "Add a task below to start tracking your research work.")
    else:
        table = pd.DataFrame(tasks)[["id", "title", "status", "priority", "due_date", "milestone"]]
        table["status"] = table["status"].map(lambda s: TASK_STATUS_LABELS.get(s, s))
        table["priority"] = table["priority"].map(lambda p: PRIORITY_LABELS.get(p, p))
        table.columns = ["ID", "Task", "Status", "Priority", "Due", "Milestone"]
        st.dataframe(table, hide_index=True)

        task_labels = {f"#{t['id']}: {t['title']}": t["id"] for t in tasks}
        chosen_label = st.selectbox("Open a task", list(task_labels), key="journal_open_task")
        task = next(t for t in tasks if t["id"] == task_labels[chosen_label])

        st.markdown(f"### {task['title']}")
        st.caption(
            f"Status: {TASK_STATUS_LABELS.get(task['status'], task['status'])} · "
            f"Priority: {PRIORITY_LABELS.get(task['priority'], task['priority'])} · "
            f"Due: {task['due_date'] or 'not set'} · Milestone: {task['milestone'] or 'none'}"
        )
        if task["description"]:
            st.text_area(
                "Description",
                value=task["description"],
                disabled=True,
                height=100,
                key=f"task_desc_{task['id']}",
            )

        s1, s2 = st.columns([3, 1])
        with s1:
            new_status = st.selectbox(
                "Change status",
                list(v.TASK_STATUSES),
                index=list(v.TASK_STATUSES).index(task["status"]),
                format_func=lambda s: TASK_STATUS_LABELS.get(s, s),
                key=f"task_status_{task['id']}",
            )
        with s2:
            st.write("")
            if st.button("Update status", key=f"task_status_btn_{task['id']}"):
                journal.set_task_status(config.db_path, task["id"], new_status)
                st.rerun()

        with st.expander("Edit this task"):
            edited = _task_form(f"task_edit_{task['id']}", _defaults(task))
            if edited is not None:
                try:
                    journal.update_task(config.db_path, task["id"], edited)
                    st.success("Task updated.")
                    st.rerun()
                except ValidationError as error:
                    st.error(str(error))

        with st.expander("Delete this task"):
            confirmed = st.checkbox("I understand this cannot be undone", key=f"task_del_ok_{task['id']}")
            if st.button("Delete task", disabled=not confirmed, key=f"task_del_{task['id']}"):
                journal.delete_task(config.db_path, task["id"])
                st.success("Task deleted.")
                st.rerun()

    st.divider()
    st.subheader("Add a task")
    new_task = _task_form("task_add", {})
    if new_task is not None:
        try:
            task_id = journal.create_task(config.db_path, new_task)
            st.success(f"Task #{task_id} added.")
        except ValidationError as error:
            st.error(str(error))

# --- Notes -------------------------------------------------------------------------
with tab_notes:
    st.markdown(
        "Use notes for daily work, research questions, hypotheses, gaps, and analysis decisions. "
        "Label a hypothesis as a hypothesis, not a finding."
    )
    n1, n2 = st.columns([2, 1])
    with n1:
        note_search = st.text_input("Search title, body, or tags", key="journal_note_search")
    with n2:
        type_filter = st.selectbox(
            "Note type",
            ["(any)", *v.NOTE_TYPES],
            format_func=lambda s: "(any)" if s == "(any)" else _label(s),
            key="journal_note_type",
        )
    notes = journal.list_notes(
        config.db_path,
        search=note_search,
        note_type="" if type_filter == "(any)" else type_filter,
    )

    st.caption(f"{len(notes)} note(s) shown.")
    if not notes:
        if journal.list_notes(config.db_path):
            render_empty_state("No notes match these filters.", "Clear a filter to see more notes.")
        else:
            render_empty_state("No notes yet.", "Add a note below to record your research thinking.")
    else:
        note_table = pd.DataFrame(notes)[["id", "title", "note_type", "tags", "updated_at"]]
        note_table["note_type"] = note_table["note_type"].map(_label)
        note_table.columns = ["ID", "Title", "Type", "Tags", "Updated"]
        st.dataframe(note_table, hide_index=True)

        note_labels = {f"#{n['id']}: {n['title']}": n["id"] for n in notes}
        chosen_note = st.selectbox("Open a note", list(note_labels), key="journal_open_note")
        note = journal.get_note(config.db_path, note_labels[chosen_note])
        if note is not None:
            st.markdown(f"### {note['title']}")
            st.caption(f"Type: {_label(note['note_type'])} · Tags: {note['tags'] or 'none'}")
            st.text_area(
                "Body", value=note["body"] or "", disabled=True, height=160, key=f"note_body_{note['id']}"
            )

            with st.expander("Edit this note"):
                edited_note = _note_form(f"note_edit_{note['id']}", _defaults(note))
                if edited_note is not None:
                    try:
                        journal.update_note(config.db_path, note["id"], edited_note)
                        st.success("Note updated.")
                        st.rerun()
                    except ValidationError as error:
                        st.error(str(error))

            with st.expander("Delete this note"):
                note_confirmed = st.checkbox(
                    "I understand this cannot be undone", key=f"note_del_ok_{note['id']}"
                )
                if st.button("Delete note", disabled=not note_confirmed, key=f"note_del_{note['id']}"):
                    journal.delete_note(config.db_path, note["id"])
                    st.success("Note deleted.")
                    st.rerun()

    st.divider()
    st.subheader("Add a note")
    new_note = _note_form("note_add", {})
    if new_note is not None:
        try:
            note_id = journal.create_note(config.db_path, new_note)
            st.success(f"Note #{note_id} added.")
        except ValidationError as error:
            st.error(str(error))
