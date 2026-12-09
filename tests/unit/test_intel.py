"""SIREN Intel: validation, placeholder exclusion, documented-mapping rule, timeline, and export."""

from __future__ import annotations

import csv
import io
import json

import pytest

from siren.services import intel
from siren.validation.validators import ValidationError


def _case(**overrides) -> dict:
    base = {
        "case_name": "Documented phishing campaign",
        "incident_year": "2022",
        "incident_category": "Cyberespionage",
        "public_summary": "The source reports a credential-harvesting campaign.",
        "evidence_confidence": "moderate",
        "attribution_confidence": "low",
        "verification_status": "requires_verification",
        "primary_source_url": "https://example.org/report",
    }
    base.update(overrides)
    return base


# --- Validation ----------------------------------------------------------------


def test_case_name_is_required(blank_db) -> None:
    with pytest.raises(ValidationError):
        intel.validate_case(_case(case_name=" "))


def test_year_before_1950_is_refused(blank_db) -> None:
    with pytest.raises(ValidationError):
        intel.validate_case(_case(incident_year="1820"))


def test_only_http_and_https_sources_are_allowed(blank_db) -> None:
    with pytest.raises(ValidationError):
        intel.validate_case(_case(primary_source_url="ftp://example.org/file"))


@pytest.mark.parametrize(
    "field,value",
    [
        ("attribution_confidence", "certain"),
        ("evidence_confidence", "proven"),
        ("verification_status", "magic"),
    ],
)
def test_unknown_controlled_values_are_refused(blank_db, field, value) -> None:
    with pytest.raises(ValidationError):
        intel.validate_case(_case(**{field: value}))


# --- CRUD and counts -----------------------------------------------------------------


def test_create_assigns_intel_code_and_refuses_duplicate_names(blank_db) -> None:
    assert intel.create_case(blank_db, _case()) == "INTEL-001"
    with pytest.raises(ValidationError, match="already exists"):
        intel.create_case(blank_db, _case(case_name="documented PHISHING campaign"))


def test_update_and_delete(blank_db) -> None:
    code = intel.create_case(blank_db, _case())
    case = intel.get_case_by_code(blank_db, code)
    intel.update_case(blank_db, case["id"], _case(public_summary="Revised summary."))
    assert intel.get_case(blank_db, case["id"])["public_summary"] == "Revised summary."
    assert intel.delete_case(blank_db, case["id"]) is True
    assert intel.delete_case(blank_db, case["id"]) is False


def test_update_missing_case_raises(blank_db) -> None:
    with pytest.raises(intel.CaseNotFoundError):
        intel.update_case(blank_db, 9999, _case())


def test_placeholders_are_excluded_from_headline_counts(db_path) -> None:
    # The seeded database holds placeholder records (PH-) and no real cases.
    assert intel.headline_case_count(db_path) == 0
    assert any(c["case_code"].startswith("PH-") for c in intel.list_cases(db_path))
    intel.create_case(db_path, _case())
    assert intel.headline_case_count(db_path) == 1


# --- Technique mappings --------------------------------------------------------------


def test_documented_mapping_requires_an_evidence_note(blank_db) -> None:
    case_id = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    with pytest.raises(ValidationError, match="evidence note"):
        intel.link_technique(blank_db, case_id, "T1566", "documented", "")


def test_proposed_mapping_needs_no_note(blank_db) -> None:
    case_id = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    intel.link_technique(blank_db, case_id, "T1566", "proposed")
    linked = intel.techniques_for_case(blank_db, case_id)
    assert [(t["technique_id"], t["mapping_status"]) for t in linked] == [("T1566", "proposed")]


def test_relinking_updates_the_mapping(blank_db) -> None:
    case_id = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    intel.link_technique(blank_db, case_id, "T1566", "proposed")
    intel.link_technique(blank_db, case_id, "T1566", "documented", "Section 3 of the source.")
    linked = intel.techniques_for_case(blank_db, case_id)
    assert len(linked) == 1
    assert linked[0]["mapping_status"] == "documented"


def test_unknown_technique_and_missing_case_are_refused(blank_db) -> None:
    case_id = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    with pytest.raises(ValidationError, match="not in the technique list"):
        intel.link_technique(blank_db, case_id, "T9999", "proposed")
    with pytest.raises(intel.CaseNotFoundError):
        intel.link_technique(blank_db, 9999, "T1566", "proposed")


def test_unlink_removes_the_mapping(blank_db) -> None:
    case_id = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    intel.link_technique(blank_db, case_id, "T1566", "proposed")
    intel.unlink_technique(blank_db, case_id, "T1566")
    assert intel.techniques_for_case(blank_db, case_id) == []


def test_filter_by_technique(blank_db) -> None:
    first = intel.get_case_by_code(blank_db, intel.create_case(blank_db, _case()))["id"]
    intel.create_case(blank_db, _case(case_name="Other documented case"))
    intel.link_technique(blank_db, first, "T1566", "proposed")
    found = intel.list_cases(blank_db, technique_code="T1566")
    assert [c["id"] for c in found] == [first]


# --- Search, timeline, export --------------------------------------------------------


def test_search_treats_wildcards_as_plain_text(blank_db) -> None:
    intel.create_case(blank_db, _case(public_summary="Reports 50% of victims"))
    intel.create_case(blank_db, _case(case_name="Unrelated case", public_summary="Nothing"))
    found = intel.list_cases(blank_db, search="50%")
    assert [c["case_name"] for c in found] == ["Documented phishing campaign"]


def test_timeline_has_only_dated_records_oldest_first(blank_db) -> None:
    intel.create_case(blank_db, _case(case_name="Later", incident_year="2024"))
    intel.create_case(blank_db, _case(case_name="Earlier", incident_year="2019"))
    intel.create_case(blank_db, _case(case_name="Undated", incident_year=""))
    years = [c["case_name"] for c in intel.timeline(blank_db)]
    assert years == ["Earlier", "Later"]


def test_csv_export_neutralizes_formula_cells(blank_db) -> None:
    intel.create_case(blank_db, _case(case_name='=HYPERLINK("http://example.org")'))
    rows = list(csv.DictReader(io.StringIO(intel.export_cases_csv(blank_db))))
    assert rows
    assert not any(cell.startswith("=") for cell in rows[0].values())


def test_json_export_has_the_documented_columns(blank_db) -> None:
    intel.create_case(blank_db, _case())
    data = json.loads(intel.export_cases_json(blank_db))
    assert set(data[0]) == set(intel.EXPORT_COLUMNS)
    assert data[0]["case_code"] == "INTEL-001"
