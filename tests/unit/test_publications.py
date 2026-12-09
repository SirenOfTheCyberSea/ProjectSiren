"""Publication library: validation, CRUD, duplicate DOIs, search, and export."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

import pytest

from siren.services import publications as pubs
from siren.validation.validators import ValidationError


def _pub(**overrides) -> dict:
    base = {
        "title": "Trust cues in online messages",
        "authors": "A. Researcher",
        "publication_year": "2021",
        "doi": "10.1000/Trust-001",
        "tags": "Trust, Deception",
        "category": "cyberpsychology",
        "key_findings": "Describes a finding in the source.",
    }
    base.update(overrides)
    return base


# --- Validation ----------------------------------------------------------------


def test_title_is_required() -> None:
    with pytest.raises(ValidationError, match="Title is required"):
        pubs.validate_publication(_pub(title="   "))


def test_defaults_never_mark_a_record_verified() -> None:
    cleaned = pubs.validate_publication(_pub())
    assert cleaned["verification_status"] == "requires_verification"
    assert cleaned["reading_status"] == "to_read"
    assert cleaned["peer_review_status"] == "unknown"


def test_doi_is_normalized_and_tags_cleaned() -> None:
    cleaned = pubs.validate_publication(_pub(doi="https://doi.org/10.1000/Trust-001"))
    assert cleaned["doi"] == "10.1000/trust-001"
    assert cleaned["tags"] == "trust, deception"


def test_year_and_sample_size_are_checked() -> None:
    with pytest.raises(ValidationError, match="Publication year"):
        pubs.validate_publication(_pub(publication_year="1200"))
    with pytest.raises(ValidationError, match="Sample size cannot be negative"):
        pubs.validate_publication(_pub(sample_size="-4"))


@pytest.mark.parametrize("url", ["javascript:alert(1)", "file:///etc/passwd"])
def test_unsafe_urls_are_rejected(url: str) -> None:
    with pytest.raises(ValidationError):
        pubs.validate_publication(_pub(source_url=url))


def test_choice_fields_must_be_known_values() -> None:
    with pytest.raises(ValidationError, match="Verification status must be one of"):
        pubs.validate_publication(_pub(verification_status="definitely-true"))


def test_long_text_is_refused() -> None:
    with pytest.raises(ValidationError, match="Key findings"):
        pubs.validate_publication(_pub(key_findings="x" * 5001))


# --- Create, read, update, delete ---------------------------------------------


def test_create_assigns_sequential_codes(blank_db: Path) -> None:
    first = pubs.create_publication(blank_db, _pub(doi="10.1000/a1"))
    second = pubs.create_publication(blank_db, _pub(title="Second", doi="10.1000/a2"))
    assert first == "PUB-0001"
    assert second == "PUB-0002"


def test_created_record_round_trips(blank_db: Path) -> None:
    code = pubs.create_publication(blank_db, _pub())
    record = pubs.get_publication_by_code(blank_db, code.lower())  # lookup is case-insensitive
    assert record is not None
    assert record["title"] == "Trust cues in online messages"
    assert record["publication_year"] == 2021
    assert record["verification_status"] == "requires_verification"
    assert record["created_at"] and record["updated_at"]


def test_duplicate_doi_is_refused_and_names_existing_record(blank_db: Path) -> None:
    pubs.create_publication(blank_db, _pub(doi="10.1000/dup"))
    with pytest.raises(pubs.DuplicateDOIError, match="PUB-0001"):
        pubs.create_publication(blank_db, _pub(title="Other", doi="https://doi.org/10.1000/DUP"))
    assert len(pubs.list_publications(blank_db)) == 1


def test_records_without_doi_do_not_conflict(blank_db: Path) -> None:
    pubs.create_publication(blank_db, _pub(doi=""))
    pubs.create_publication(blank_db, _pub(title="No DOI either", doi=""))
    assert len(pubs.list_publications(blank_db)) == 2


def test_update_keeps_own_doi_but_refuses_another_records_doi(blank_db: Path) -> None:
    first_code = pubs.create_publication(blank_db, _pub(doi="10.1000/one"))
    pubs.create_publication(blank_db, _pub(title="Second", doi="10.1000/two"))
    first = pubs.get_publication_by_code(blank_db, first_code)
    pubs.update_publication(blank_db, first["id"], _pub(doi="10.1000/one", key_findings="Revised"))
    assert pubs.get_publication(blank_db, first["id"])["key_findings"] == "Revised"
    with pytest.raises(pubs.DuplicateDOIError):
        pubs.update_publication(blank_db, first["id"], _pub(doi="10.1000/two"))


def test_update_missing_record_raises(blank_db: Path) -> None:
    with pytest.raises(pubs.PublicationNotFoundError):
        pubs.update_publication(blank_db, 999, _pub())


def test_delete_removes_record_and_reports_missing(blank_db: Path) -> None:
    code = pubs.create_publication(blank_db, _pub())
    record_id = pubs.get_publication_by_code(blank_db, code)["id"]
    assert pubs.delete_publication(blank_db, record_id) is True
    assert pubs.get_publication(blank_db, record_id) is None
    assert pubs.delete_publication(blank_db, record_id) is False


# --- Search and filters ----------------------------------------------------------


@pytest.fixture
def library(blank_db: Path) -> Path:
    pubs.create_publication(
        blank_db,
        _pub(
            title="Trust and Deception",
            publication_year="2015",
            doi="10.1000/l1",
            category="deception",
            tags="trust",
        ),
    )
    pubs.create_publication(
        blank_db,
        _pub(
            title="Attachment styles",
            publication_year="2020",
            doi="10.1000/l2",
            category="attachment",
            tags="bonding",
        ),
    )
    pubs.create_publication(
        blank_db,
        _pub(
            title="100% pure synthetic",
            publication_year="2023",
            doi="10.1000/l3",
            category="attachment",
            tags="synthetic",
        ),
    )
    return blank_db


def _titles(records: list[dict]) -> list[str]:
    return [r["title"] for r in records]


def test_search_is_case_insensitive(library: Path) -> None:
    assert _titles(pubs.list_publications(library, search="TRUST")) == ["Trust and Deception"]


def test_search_wildcards_match_literally(library: Path) -> None:
    # "%" must match only the title that contains a percent sign, not every record.
    assert _titles(pubs.list_publications(library, search="100%")) == ["100% pure synthetic"]
    assert pubs.list_publications(library, search="%") != []
    assert _titles(pubs.list_publications(library, search="%")) == ["100% pure synthetic"]
    # "_" appears in no title, so a literal search finds nothing.
    assert pubs.list_publications(library, search="_") == []


def test_search_with_sql_syntax_is_treated_as_text(library: Path) -> None:
    assert pubs.list_publications(library, search="' OR '1'='1") == []
    assert pubs.list_publications(library, search="x'); DROP TABLE research_publications; --") == []
    assert len(pubs.list_publications(library)) == 3  # table intact


def test_year_range_filter(library: Path) -> None:
    found = pubs.list_publications(library, year_from=2016, year_to=2022)
    assert _titles(found) == ["Attachment styles"]


def test_category_and_tag_filters(library: Path) -> None:
    assert _titles(pubs.list_publications(library, category="attachment")) == [
        "100% pure synthetic",
        "Attachment styles",
    ]
    assert _titles(pubs.list_publications(library, tag="trust")) == ["Trust and Deception"]


def test_verification_filter(library: Path) -> None:
    code = pubs.list_publications(library, search="Attachment")[0]["publication_code"]
    record = pubs.get_publication_by_code(library, code)
    pubs.update_publication(
        library,
        record["id"],
        _pub(
            title="Attachment styles",
            publication_year="2020",
            doi="10.1000/l2",
            verification_status="verified",
        ),
    )
    assert _titles(pubs.list_publications(library, verification_status="verified")) == ["Attachment styles"]


def test_newest_year_first(library: Path) -> None:
    years = [r["publication_year"] for r in pubs.list_publications(library)]
    assert years == sorted(years, reverse=True)


def test_list_categories_distinct(library: Path) -> None:
    assert pubs.list_categories(library) == ["attachment", "deception"]


# --- Export ------------------------------------------------------------------------


def test_csv_export_has_header_and_one_row_per_record(library: Path) -> None:
    rows = list(csv.DictReader(io.StringIO(pubs.export_publications_csv(library))))
    assert len(rows) == 3
    assert "publication_code" in rows[0] and "verification_status" in rows[0]


def test_csv_export_neutralizes_formula_injection(blank_db: Path) -> None:
    pubs.create_publication(blank_db, _pub(title='=HYPERLINK("http://evil.example")', doi="10.1000/f1"))
    text = pubs.export_publications_csv(blank_db)
    rows = list(csv.DictReader(io.StringIO(text)))
    assert rows[0]["title"].startswith("'=HYPERLINK")
    assert "\n=HYPERLINK" not in text


def test_json_export_is_valid_and_complete(library: Path) -> None:
    data = json.loads(pubs.export_publications_json(library))
    assert len(data) == 3
    assert all("publication_code" in item for item in data)
