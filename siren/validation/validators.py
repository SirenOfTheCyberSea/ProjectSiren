"""Input validation for research records.

Each validator either returns the cleaned value or raises ``ValidationError``
with a message a researcher can act on. Validators never change stored data;
they only check it.
"""

from __future__ import annotations

import re
from datetime import date
from urllib.parse import urlparse

_DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$")
_CODE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{1,39}$")


class ValidationError(ValueError):
    """Raised when user-supplied data does not meet the rules."""


def require_text(value: str | None, field: str, max_length: int = 2000) -> str:
    """Return the stripped text, or raise if it is empty or too long."""
    text = (value or "").strip()
    if not text:
        raise ValidationError(f"{field} is required.")
    if len(text) > max_length:
        raise ValidationError(f"{field} must be {max_length} characters or fewer.")
    return text


def optional_text(value: str | None, field: str, max_length: int = 5000) -> str:
    """Return stripped text (possibly empty), or raise if it is too long."""
    text = (value or "").strip()
    if len(text) > max_length:
        raise ValidationError(f"{field} must be {max_length} characters or fewer.")
    return text


def validate_code(value: str | None, field: str = "Code") -> str:
    """Validate a short identifier such as ``SIREN-001`` or ``PUB-0001``."""
    code = require_text(value, field, max_length=40)
    if not _CODE_PATTERN.match(code):
        raise ValidationError(
            f"{field} may contain letters, digits, '-', '_' and '.', and must be 2 to 40 characters."
        )
    return code.upper()


def validate_year(
    value: int | str | None, field: str = "Year", *, allow_empty: bool = True, minimum: int = 1800
) -> int | None:
    """Validate a four-digit calendar year, not in the future."""
    if value is None or (isinstance(value, str) and not value.strip()):
        if allow_empty:
            return None
        raise ValidationError(f"{field} is required.")
    try:
        year = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a whole number, such as 2023.") from exc
    latest = date.today().year + 1
    if not minimum <= year <= latest:
        raise ValidationError(f"{field} must be between {minimum} and {latest}.")
    return year


def validate_non_negative_int(value: int | str | None, field: str, *, allow_empty: bool = True) -> int | None:
    """Validate an integer that cannot be negative (for example, a sample size)."""
    if value is None or (isinstance(value, str) and not value.strip()):
        if allow_empty:
            return None
        raise ValidationError(f"{field} is required.")
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a whole number.") from exc
    if number < 0:
        raise ValidationError(f"{field} cannot be negative.")
    return number


def normalize_doi(value: str | None) -> str | None:
    """Return a lowercase DOI without a resolver prefix, or None if blank.

    Accepts ``10.1000/xyz``, ``doi:10.1000/xyz`` and ``https://doi.org/10.1000/xyz``.
    """
    if value is None or not value.strip():
        return None
    doi = value.strip()
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi, flags=re.IGNORECASE)
    doi = doi.strip().lower()
    if not _DOI_PATTERN.match(doi):
        raise ValidationError("DOI must look like 10.1000/example (letters, digits and symbols).")
    return doi


def validate_url(value: str | None, field: str = "URL") -> str:
    """Allow an empty value, or an http(s) URL. Other schemes are refused."""
    url = (value or "").strip()
    if not url:
        return ""
    if len(url) > 2000:
        raise ValidationError(f"{field} must be 2000 characters or fewer.")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValidationError(f"{field} must start with http:// or https:// and include a domain.")
    return url


def parse_tags(value: str | None) -> str:
    """Normalize a comma-separated tag string: lowercase, trimmed, no duplicates."""
    if not value:
        return ""
    seen: list[str] = []
    for raw in value.split(","):
        tag = re.sub(r"\s+", "-", raw.strip().lower())
        tag = re.sub(r"[^a-z0-9_-]", "", tag)
        if tag and tag not in seen:
            seen.append(tag)
    return ", ".join(seen)
