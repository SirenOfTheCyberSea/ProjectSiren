"""Research Journal: task and note validation, dates, filters, ordering, and overdue counts."""

from __future__ import annotations

import pytest

from siren.services import journal
from siren.validation.validators import ValidationError


def _task(**overrides) -> dict:
    base = {"title": "Draft the method section", "status": "todo", "priority": "medium"}
    base.update(overrides)
    return base


# --- Task validation --------------------------------------------------------------


def test_task_title_is_required(blank_db) -> None:
    with pytest.raises(ValidationError):
        journal.validate_task(_task(title=" "))


@pytest.mark.parametrize("field,value", [("status", "finished"), ("priority", "urgent")])
def test_unknown_task_status_or_priority_is_refused(blank_db, field, value) -> None:
    with pytest.raises(ValidationError):
        journal.validate_task(_task(**{field: value}))


@pytest.mark.parametrize("due", ["2027-3-1", "31-03-2027", "2027-02-30", "2027-13-01"])
def test_bad_due_dates_are_refused(blank_db, due) -> None:
    with pytest.raises(ValidationError):
        journal.validate_task(_task(due_date=due))


def test_empty_due_date_is_allowed(blank_db) -> None:
    assert journal.validate_task(_task(due_date=""))["due_date"] == ""


# --- Task CRUD and filters -------------------------------------------------------


def test_create_update_status_and_delete_task(blank_db) -> None:
    task_id = journal.create_task(blank_db, _task(due_date="2030-05-01", milestone="Pilot"))
    assert journal.list_tasks(blank_db)[0]["due_date"] == "2030-05-01"

    journal.update_task(blank_db, task_id, _task(title="Renamed", due_date="2030-05-02", milestone="Pilot"))
    assert journal.list_tasks(blank_db)[0]["title"] == "Renamed"

    journal.set_task_status(blank_db, task_id, "done")
    assert journal.list_tasks(blank_db, status="done")[0]["id"] == task_id

    assert journal.delete_task(blank_db, task_id) is True
    assert journal.delete_task(blank_db, task_id) is False


def test_update_missing_task_raises(blank_db) -> None:
    with pytest.raises(ValidationError):
        journal.update_task(blank_db, 9999, _task())


def test_set_status_rejects_unknown_value(blank_db) -> None:
    task_id = journal.create_task(blank_db, _task())
    with pytest.raises(ValidationError):
        journal.set_task_status(blank_db, task_id, "maybe")


def test_milestone_filter(blank_db) -> None:
    journal.create_task(blank_db, _task(title="Pilot task", milestone="Pilot"))
    journal.create_task(blank_db, _task(title="Other task", milestone="Later"))
    assert [t["title"] for t in journal.list_tasks(blank_db, milestone="Pilot")] == ["Pilot task"]


def test_tasks_order_by_due_date_then_priority_with_undated_last(blank_db) -> None:
    journal.create_task(blank_db, _task(title="No date", priority="critical"))
    journal.create_task(blank_db, _task(title="Later", due_date="2031-01-01", priority="low"))
    journal.create_task(blank_db, _task(title="Sooner low", due_date="2030-01-01", priority="low"))
    journal.create_task(blank_db, _task(title="Sooner high", due_date="2030-01-01", priority="high"))
    titles = [t["title"] for t in journal.list_tasks(blank_db)]
    assert titles == ["Sooner high", "Sooner low", "Later", "No date"]


def test_summary_counts_overdue_open_tasks_only(blank_db) -> None:
    journal.create_task(blank_db, _task(title="Past and open", due_date="2000-01-01"))
    done_id = journal.create_task(blank_db, _task(title="Past but done", due_date="2000-01-01"))
    journal.set_task_status(blank_db, done_id, "done")
    journal.create_task(blank_db, _task(title="Future", due_date="2999-01-01"))
    summary = journal.task_summary(blank_db)
    assert summary == {"total": 3, "open": 2, "done": 1, "overdue": 1}


# --- Notes -------------------------------------------------------------------------


def test_unknown_note_type_is_refused(blank_db) -> None:
    with pytest.raises(ValidationError):
        journal.validate_note({"title": "Note", "note_type": "rumour"})


def test_note_create_update_delete_and_get(blank_db) -> None:
    note_id = journal.create_note(blank_db, {"title": "First thought", "body": "Draft.", "tags": "a, b"})
    note = journal.get_note(blank_db, note_id)
    assert note["title"] == "First thought"
    assert note["note_type"] == "daily_note"

    journal.update_note(blank_db, note_id, {"title": "Revised", "note_type": "hypothesis", "body": "X"})
    assert journal.get_note(blank_db, note_id)["note_type"] == "hypothesis"

    assert journal.delete_note(blank_db, note_id) is True
    assert journal.get_note(blank_db, note_id) is None


def test_note_search_treats_wildcards_as_plain_text(blank_db) -> None:
    journal.create_note(blank_db, {"title": "Mentions 100% effect"})
    journal.create_note(blank_db, {"title": "Unrelated"})
    assert [n["title"] for n in journal.list_notes(blank_db, search="100%")] == ["Mentions 100% effect"]


def test_note_type_filter(blank_db) -> None:
    journal.create_note(blank_db, {"title": "A", "note_type": "hypothesis"})
    journal.create_note(blank_db, {"title": "B", "note_type": "daily_note"})
    assert [n["title"] for n in journal.list_notes(blank_db, note_type="hypothesis")] == ["A"]


def test_note_linked_to_unknown_project_is_refused(blank_db) -> None:
    with pytest.raises(ValidationError):
        journal.create_note(blank_db, {"title": "Orphan"}, project_code="NOPE-999")
