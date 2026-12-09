"""Citation exports: BibTeX and RIS escaping, entry types, missing fields, and duplicate keys."""

from __future__ import annotations

from siren.services import citations as cit
from siren.services import publications as pubs


def _record(**overrides) -> dict:
    base = {
        "title": "Trust cues in online messages",
        "authors": "Smith, J.; Jones, K.",
        "publication_year": 2021,
        "publication_type": "journal article",
        "journal_or_publisher": "Journal of Examples",
        "doi": "10.1000/trust-001",
        "source_url": "https://example.org/paper",
        "verification_status": "requires_verification",
    }
    base.update(overrides)
    return base


# --- BibTeX -----------------------------------------------------------------------


def test_bibtex_article_has_expected_fields_and_verification_note() -> None:
    entry = cit.to_bibtex(_record())
    assert entry.startswith("@article{Smith2021,")
    assert "author = {Smith, J. and Jones, K.}" in entry
    assert "journal = {Journal of Examples}" in entry
    assert "doi = {10.1000/trust-001}" in entry
    assert r"note = {SIREN verification status: requires\_verification}" in entry


def test_bibtex_escapes_special_characters_in_titles() -> None:
    entry = cit.to_bibtex(_record(title="Rates & shares: 50% of $5 #1 under_score {x}"))
    assert r"Rates \& shares: 50\% of \$5 \#1 under\_score \{x\}" in entry


def test_bibtex_book_uses_publisher_and_misc_is_the_fallback() -> None:
    assert cit.to_bibtex(_record(publication_type="book")).startswith("@book{")
    assert "publisher = {Journal of Examples}" in cit.to_bibtex(_record(publication_type="book"))
    assert cit.to_bibtex(_record(publication_type="")).startswith("@misc{")


def test_missing_fields_are_left_out_not_invented() -> None:
    entry = cit.to_bibtex({"title": "Bare record", "verification_status": "verified"})
    assert "doi" not in entry
    assert "url" not in entry
    assert "year" not in entry
    assert "author" not in entry


def test_line_breaks_cannot_break_the_entry() -> None:
    entry = cit.to_bibtex(_record(title="First line\nsecond line"))
    assert "title = {First line second line}" in entry


def test_braces_are_removed_from_doi_and_url() -> None:
    entry = cit.to_bibtex(_record(doi="10.1000/a}b", source_url="https://example.org/{x}"))
    assert "doi = {10.1000/ab}" in entry
    assert "url = {https://example.org/x}" in entry


def test_duplicate_keys_get_letter_suffixes() -> None:
    library = cit.bibtex_library([_record(), _record(title="Second paper"), _record(title="Third paper")])
    assert "@article{Smith2021," in library
    assert "@article{Smith2021a," in library
    assert "@article{Smith2021b," in library


def test_suffix_sequence_continues_past_z() -> None:
    assert cit._suffix(0) == "a"
    assert cit._suffix(25) == "z"
    assert cit._suffix(26) == "aa"
    assert cit._suffix(27) == "ab"


# --- RIS --------------------------------------------------------------------------


def test_ris_record_structure() -> None:
    ris = cit.to_ris(_record())
    lines = ris.splitlines()
    assert lines[0] == "TY  - JOUR"
    assert lines[-1] == "ER  - "
    assert "AU  - Smith, J." in lines
    assert "AU  - Jones, K." in lines
    assert "PY  - 2021" in lines
    assert "JO  - Journal of Examples" in lines
    assert "DO  - 10.1000/trust-001" in lines
    assert "N1  - SIREN verification status: requires_verification" in lines


def test_ris_line_breaks_cannot_inject_tags() -> None:
    ris = cit.to_ris(_record(title="Real title\nER  - injected"))
    assert "ER  - injected" not in ris.splitlines()
    assert ris.count("ER  - ") == 1


def test_ris_library_separates_records() -> None:
    library = cit.ris_library([_record(), _record(title="Second")])
    assert library.count("TY  - JOUR") == 2
    assert library.count("ER  - ") == 2


# --- Round trip through the real library -------------------------------------------


def test_exports_work_on_records_from_the_library(blank_db) -> None:
    pubs.create_publication(
        blank_db,
        {
            "title": "Library record",
            "authors": "Lee, A.",
            "publication_year": "2019",
            "publication_type": "book",
            "journal_or_publisher": "Example Press",
            "doi": "10.1000/lib-1",
        },
    )
    records = pubs.list_publications(blank_db)
    bib = cit.bibtex_library(records)
    ris = cit.ris_library(records)
    assert "@book{Lee2019," in bib
    assert "publisher = {Example Press}" in bib
    assert "TY  - BOOK" in ris
    assert "DO  - 10.1000/lib-1" in ris
