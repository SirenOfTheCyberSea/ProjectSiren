"""Theory library: validation, CRUD, name uniqueness, status filters, and publication links."""

from __future__ import annotations

import pytest

from siren.services import publications as pubs
from siren.services import theories as th
from siren.validation.validators import ValidationError


def _theory(**overrides) -> dict:
    base = {
        "name": "Trust transfer model",
        "category": "trust",
        "description": "A model of how trust moves between senders.",
        "theory_status": "proposed_hypothesis",
        "verification_status": "requires_verification",
    }
    base.update(overrides)
    return base


def _pub(db_path, title: str = "Source one") -> int:
    code = pubs.create_publication(db_path, {"title": title, "publication_year": "2020"})
    return pubs.get_publication_by_code(db_path, code)["id"]


# --- Validation ----------------------------------------------------------------


def test_name_is_required(blank_db) -> None:
    with pytest.raises(ValidationError):
        th.validate_theory(_theory(name="   "))


def test_unknown_status_is_refused(blank_db) -> None:
    with pytest.raises(ValidationError):
        th.validate_theory(_theory(theory_status="proven_fact"))


def test_unknown_verification_status_is_refused(blank_db) -> None:
    with pytest.raises(ValidationError):
        th.validate_theory(_theory(verification_status="checked_by_magic"))


def test_defaults_are_unverified_hypothesis(blank_db) -> None:
    cleaned = th.validate_theory({"name": "Plain idea"})
    assert cleaned["theory_status"] == "proposed_hypothesis"
    assert cleaned["verification_status"] == "requires_verification"


# --- CRUD -----------------------------------------------------------------------


def test_create_assigns_sequential_code(blank_db) -> None:
    assert th.create_theory(blank_db, _theory()) == "THY-001"
    assert th.create_theory(blank_db, _theory(name="Second idea")) == "THY-002"


def test_name_is_unique_case_insensitively(blank_db) -> None:
    th.create_theory(blank_db, _theory())
    with pytest.raises(ValidationError, match="already exists"):
        th.create_theory(blank_db, _theory(name="trust TRANSFER model"))


def test_update_changes_fields_and_keeps_name_check(blank_db) -> None:
    code = th.create_theory(blank_db, _theory())
    other = th.create_theory(blank_db, _theory(name="Other idea"))
    theory = th.get_theory_by_code(blank_db, code)
    th.update_theory(blank_db, theory["id"], _theory(description="Revised text."))
    assert th.get_theory(blank_db, theory["id"])["description"] == "Revised text."
    with pytest.raises(ValidationError):
        th.update_theory(blank_db, theory["id"], _theory(name="Other idea"))
    assert other == "THY-002"


def test_update_missing_theory_raises(blank_db) -> None:
    with pytest.raises(th.TheoryNotFoundError):
        th.update_theory(blank_db, 9999, _theory())


def test_delete_reports_whether_a_row_was_removed(blank_db) -> None:
    code = th.create_theory(blank_db, _theory())
    theory_id = th.get_theory_by_code(blank_db, code)["id"]
    assert th.delete_theory(blank_db, theory_id) is True
    assert th.delete_theory(blank_db, theory_id) is False


def test_get_by_code_ignores_case_and_spaces(blank_db) -> None:
    code = th.create_theory(blank_db, _theory())
    assert th.get_theory_by_code(blank_db, f"  {code.lower()} ")["name"] == "Trust transfer model"


# --- Listing and filters --------------------------------------------------------


def test_filter_by_evidence_status(blank_db) -> None:
    th.create_theory(blank_db, _theory())
    th.create_theory(blank_db, _theory(name="Project idea", theory_status="project_concept"))
    found = th.list_theories(blank_db, theory_status="project_concept")
    assert [t["name"] for t in found] == ["Project idea"]


def test_search_treats_wildcards_as_plain_text(blank_db) -> None:
    th.create_theory(blank_db, _theory(description="Covers 100% of cases"))
    th.create_theory(blank_db, _theory(name="Unrelated idea", description="Nothing here"))
    assert [t["name"] for t in th.list_theories(blank_db, search="100%")] == ["Trust transfer model"]
    assert th.list_theories(blank_db, search="%") != []
    assert [t["name"] for t in th.list_theories(blank_db, search="%")] == ["Trust transfer model"]


# --- Publication links ----------------------------------------------------------


def test_link_and_unlink_publication(blank_db) -> None:
    theory_id = th.get_theory_by_code(blank_db, th.create_theory(blank_db, _theory()))["id"]
    pub_id = _pub(blank_db)
    th.link_publication(blank_db, theory_id, pub_id)
    th.link_publication(blank_db, theory_id, pub_id)  # repeating a link is harmless
    linked = th.publications_for_theory(blank_db, theory_id)
    assert [p["id"] for p in linked] == [pub_id]
    th.unlink_publication(blank_db, theory_id, pub_id)
    assert th.publications_for_theory(blank_db, theory_id) == []


def test_deleting_a_theory_keeps_its_publications(blank_db) -> None:
    code = th.create_theory(blank_db, _theory())
    theory_id = th.get_theory_by_code(blank_db, code)["id"]
    pub_id = _pub(blank_db)
    th.link_publication(blank_db, theory_id, pub_id)
    th.delete_theory(blank_db, theory_id)
    assert pubs.get_publication(blank_db, pub_id) is not None
