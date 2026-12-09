"""Input validation rules."""

from __future__ import annotations

import pytest

from siren.validation.validators import (
    ValidationError,
    normalize_doi,
    optional_text,
    parse_tags,
    require_text,
    validate_code,
    validate_non_negative_int,
    validate_url,
    validate_year,
)


def test_require_text_strips_and_rejects_blank() -> None:
    assert require_text("  hello  ", "Title") == "hello"
    with pytest.raises(ValidationError, match="Title is required"):
        require_text("   ", "Title")


def test_require_text_enforces_length() -> None:
    with pytest.raises(ValidationError, match="10 characters or fewer"):
        require_text("x" * 11, "Name", max_length=10)


def test_optional_text_allows_empty() -> None:
    assert optional_text(None, "Notes") == ""


@pytest.mark.parametrize("value", ["SIREN-001", "pub_2024.a", "abc"])
def test_validate_code_accepts_identifiers(value: str) -> None:
    assert validate_code(value) == value.upper()


@pytest.mark.parametrize("value", ["a", "bad code", "../etc", "x" * 41, "-leading"])
def test_validate_code_rejects_unsafe_identifiers(value: str) -> None:
    with pytest.raises(ValidationError):
        validate_code(value)


def test_validate_year_bounds() -> None:
    assert validate_year(2020) == 2020
    assert validate_year("1999") == 1999
    assert validate_year("") is None
    with pytest.raises(ValidationError):
        validate_year(1700)
    with pytest.raises(ValidationError):
        validate_year(9999)
    with pytest.raises(ValidationError):
        validate_year("twenty")


def test_validate_year_required_when_not_optional() -> None:
    with pytest.raises(ValidationError, match="required"):
        validate_year(None, "Incident year", allow_empty=False)


def test_non_negative_int() -> None:
    assert validate_non_negative_int("12", "Sample size") == 12
    assert validate_non_negative_int(None, "Sample size") is None
    with pytest.raises(ValidationError, match="cannot be negative"):
        validate_non_negative_int(-1, "Sample size")
    with pytest.raises(ValidationError, match="whole number"):
        validate_non_negative_int("3.5", "Sample size")


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("10.1000/XYZ123", "10.1000/xyz123"),
        ("doi:10.1000/xyz", "10.1000/xyz"),
        ("https://doi.org/10.1000/xyz", "10.1000/xyz"),
        ("https://dx.doi.org/10.1000/xyz", "10.1000/xyz"),
        ("  ", None),
        (None, None),
    ],
)
def test_normalize_doi(raw: str | None, expected: str | None) -> None:
    assert normalize_doi(raw) == expected


@pytest.mark.parametrize("raw", ["not-a-doi", "10.12/short", "https://example.com/paper"])
def test_normalize_doi_rejects_invalid(raw: str) -> None:
    with pytest.raises(ValidationError):
        normalize_doi(raw)


def test_validate_url_accepts_http_and_https_only() -> None:
    assert validate_url("https://example.org/page") == "https://example.org/page"
    assert validate_url("") == ""
    for bad in ("javascript:alert(1)", "file:///etc/passwd", "ftp://example.org", "https://"):
        with pytest.raises(ValidationError):
            validate_url(bad)


def test_parse_tags_normalizes_and_deduplicates() -> None:
    assert parse_tags(" Trust, TRUST , social engineering,, ") == "trust, social-engineering"
    assert parse_tags(None) == ""
