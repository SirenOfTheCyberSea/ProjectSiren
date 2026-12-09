"""CSV import: preview checks, refusals, forced verification status, and confirmed commits."""

from __future__ import annotations

import csv
import io

from siren.services import publication_import as pimport
from siren.services import publications as pubs


def _csv(rows: list[dict], headers: list[str] | None = None) -> bytes:
    headers = headers or ["title", "authors", "publication_year", "doi", "verification_status"]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=headers, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


# --- File-level refusals --------------------------------------------------------


def test_file_over_the_size_limit_is_refused(blank_db) -> None:
    preview = pimport.preview_publications_csv(blank_db, b"x" * (pimport.MAX_BYTES + 1))
    assert "larger than" in preview.fatal_error


def test_non_utf8_file_is_refused(blank_db) -> None:
    preview = pimport.preview_publications_csv(blank_db, "title\ncafé".encode("latin-1"))
    assert "UTF-8" in preview.fatal_error


def test_missing_title_column_is_refused(blank_db) -> None:
    preview = pimport.preview_publications_csv(blank_db, b"authors,doi\nA,10.1/x\n")
    assert "include 'title'" in preview.fatal_error


# --- Row checks -----------------------------------------------------------------


def test_valid_rows_are_ready_and_blank_lines_are_skipped(blank_db) -> None:
    raw = _csv([{"title": "First source"}, {}, {"title": "Second source"}])
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert [r.title for r in preview.ok_rows] == ["First source", "Second source"]
    assert preview.refused_rows == []


def test_file_cannot_mark_records_verified(blank_db) -> None:
    raw = _csv([{"title": "Claims verified", "verification_status": "verified"}])
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert preview.ok_rows[0].data["verification_status"] == "requires_verification"


def test_bad_year_refuses_only_that_row(blank_db) -> None:
    raw = _csv(
        [
            {"title": "Good", "publication_year": "2020"},
            {"title": "Bad year", "publication_year": "20x0"},
        ]
    )
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert [r.title for r in preview.ok_rows] == ["Good"]
    assert preview.refused_rows[0].line == 3
    assert preview.refused_rows[0].title == "Bad year"


def test_duplicate_doi_within_file_is_refused(blank_db) -> None:
    raw = _csv(
        [
            {"title": "One", "doi": "10.1000/dup"},
            {"title": "Two", "doi": "10.1000/DUP"},
        ]
    )
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert len(preview.ok_rows) == 1
    assert "repeated in this file (line 2)" in preview.refused_rows[0].message


def test_doi_already_in_library_is_refused_with_its_code(blank_db) -> None:
    existing = pubs.create_publication(blank_db, {"title": "Existing", "doi": "10.1000/known"})
    raw = _csv([{"title": "Again", "doi": "10.1000/known"}])
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert preview.ok_rows == []
    assert existing in preview.refused_rows[0].message


def test_unknown_columns_are_reported_as_ignored(blank_db) -> None:
    raw = _csv([{"title": "Has extra"}], headers=["title", "favourite_colour"])
    preview = pimport.preview_publications_csv(blank_db, raw)
    assert preview.ignored_columns == ["favourite_colour"]


def test_row_limit_is_enforced(blank_db) -> None:
    rows = [{"title": f"Source {i}"} for i in range(pimport.MAX_ROWS + 5)]
    preview = pimport.preview_publications_csv(blank_db, _csv(rows))
    assert len(preview.rows) == pimport.MAX_ROWS
    assert "Only the first" in preview.fatal_error


# --- Commit ---------------------------------------------------------------------


def test_commit_saves_only_ok_rows(blank_db) -> None:
    raw = _csv([{"title": "Keep"}, {"title": "Refuse", "publication_year": "abc"}])
    preview = pimport.preview_publications_csv(blank_db, raw)
    codes, failures = pimport.commit_import(blank_db, preview)
    assert len(codes) == 1 and failures == []
    titles = [p["title"] for p in pubs.list_publications(blank_db)]
    assert titles == ["Keep"]


def test_doi_taken_after_preview_is_reported_not_raised(blank_db) -> None:
    raw = _csv([{"title": "Late clash", "doi": "10.1000/late"}, {"title": "Fine"}])
    preview = pimport.preview_publications_csv(blank_db, raw)
    pubs.create_publication(blank_db, {"title": "Someone else", "doi": "10.1000/late"})
    codes, failures = pimport.commit_import(blank_db, preview)
    assert len(codes) == 1
    assert len(failures) == 1 and "Late clash" in failures[0]


def test_template_headers_are_all_importable() -> None:
    importable = set(pimport.IMPORTABLE)
    assert set(pimport.TEMPLATE_HEADERS) <= importable
    first_line = pimport.template_csv().splitlines()[0]
    assert first_line.split(",") == list(pimport.TEMPLATE_HEADERS)
