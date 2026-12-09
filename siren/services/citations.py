"""Citation exports: BibTeX and RIS.

Exports keep the verification status in a note field, so a citation copied out of SIREN
still shows whether a person has checked it. Missing fields are left out, never invented.
"""

from __future__ import annotations

import re
from typing import Any

_BIBTEX_SPECIAL = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
}


def _one_line(text: Any) -> str:
    """Collapse line breaks and runs of spaces, so a field cannot break the record structure."""
    return " ".join(str(text or "").split())


def _raw_value(text: Any) -> str:
    """Single-line value for fields that are not escaped (DOI, URL). Braces would close BibTeX fields."""
    return _one_line(text).replace("{", "").replace("}", "")


def _split_authors(authors: str) -> list[str]:
    """Split a free-text author list. Accepts ';' or ' and ' as separators."""
    text = _one_line(authors).replace(" & ", " and ")
    parts = re.split(r";|\band\b", text)
    return [p.strip() for p in parts if p.strip()]


def _surname(name: str) -> str:
    """Best-effort surname: the last word, unless the name is written 'Surname, Initials'."""
    if "," in name:
        return name.split(",", 1)[0].strip()
    words = name.split()
    return words[-1] if words else ""


def bibtex_key(record: dict[str, Any]) -> str:
    authors = _split_authors(record.get("authors") or "")
    surname = _surname(authors[0]) if authors else "anon"
    year = str(record.get("publication_year") or "nd")
    stem = re.sub(r"[^A-Za-z0-9]", "", surname) or "anon"
    return f"{stem}{year}"


def _bib_escape(text: str) -> str:
    return "".join(_BIBTEX_SPECIAL.get(ch, ch) for ch in _one_line(text))


def _entry_type(record: dict[str, Any]) -> str:
    publication_type = (record.get("publication_type") or "").lower()
    if "book" in publication_type:
        return "book"
    if "journal" in publication_type or "article" in publication_type:
        return "article"
    return "misc"


def to_bibtex(record: dict[str, Any], key: str | None = None) -> str:
    """Return one BibTeX entry for a publication record. ``key`` overrides the generated key."""
    kind = _entry_type(record)
    fields: list[tuple[str, str]] = []
    authors = _split_authors(record.get("authors") or "")
    if authors:
        fields.append(("author", " and ".join(authors)))
    fields.append(("title", _bib_escape(record["title"])))
    if record.get("publication_year"):
        fields.append(("year", str(record["publication_year"])))
    venue = record.get("journal_or_publisher") or ""
    if venue:
        fields.append(("journal" if kind == "article" else "publisher", _bib_escape(venue)))
    if record.get("doi"):
        fields.append(("doi", _raw_value(record["doi"])))
    if record.get("source_url"):
        fields.append(("url", _raw_value(record["source_url"])))
    fields.append(
        ("note", _bib_escape(f"SIREN verification status: {record.get('verification_status', 'unknown')}"))
    )
    body = ",\n".join(f"  {name} = {{{value}}}" for name, value in fields)
    return f"@{kind}{{{key or bibtex_key(record)},\n{body}\n}}"


def bibtex_library(records: list[dict[str, Any]]) -> str:
    """One BibTeX file. Keys that would repeat get a letter suffix (Smith2020, Smith2020a, ...)."""
    used: dict[str, int] = {}
    entries = []
    for record in records:
        base = bibtex_key(record)
        count = used.get(base, 0)
        used[base] = count + 1
        key = base if count == 0 else f"{base}{_suffix(count - 1)}"
        entries.append(to_bibtex(record, key))
    return "\n\n".join(entries) + ("\n" if entries else "")


def _suffix(index: int) -> str:
    """0 -> 'a', 1 -> 'b', ... 25 -> 'z', 26 -> 'aa'."""
    letters = ""
    n = index
    while True:
        letters = chr(ord("a") + n % 26) + letters
        n = n // 26 - 1
        if n < 0:
            return letters


def to_ris(record: dict[str, Any]) -> str:
    """Return one RIS record (compatible with common reference managers)."""
    kind = _entry_type(record)
    ris_type = {"article": "JOUR", "book": "BOOK"}.get(kind, "GEN")
    lines = [f"TY  - {ris_type}"]
    lines += [f"AU  - {author}" for author in _split_authors(record.get("authors") or "")]
    lines.append(f"TI  - {_one_line(record['title'])}")
    if record.get("publication_year"):
        lines.append(f"PY  - {_one_line(record['publication_year'])}")
    venue = _one_line(record.get("journal_or_publisher"))
    if venue:
        lines.append(f"{'JO' if kind == 'article' else 'PB'}  - {venue}")
    if record.get("doi"):
        lines.append(f"DO  - {_one_line(record['doi'])}")
    if record.get("source_url"):
        lines.append(f"UR  - {_one_line(record['source_url'])}")
    lines.append(f"N1  - SIREN verification status: {record.get('verification_status', 'unknown')}")
    lines.append("ER  - ")
    return "\n".join(lines)


def ris_library(records: list[dict[str, Any]]) -> str:
    return "\n\n".join(to_ris(r) for r in records) + ("\n" if records else "")
