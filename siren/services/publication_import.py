"""CSV import for publications, with a preview the researcher must confirm.

Flow:
1. ``preview_publications_csv`` reads the file and checks every row. Nothing is saved.
2. The researcher reviews the rows that will be added and the rows that were refused.
3. ``commit_import`` saves only the rows the researcher confirmed, and only rows that passed checks.

Safety rules:
* Files over 2 MB and more than 2,000 rows are refused.
* Imported records are always stored as "requires verification", whatever the file says.
  Verification must be a deliberate step by the researcher.
* Duplicate DOIs, both against the library and within the file, are refused row by row.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from siren.services import publications as pubs
from siren.validation.validators import ValidationError

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 2000
IMPORTABLE = tuple(c for c in pubs.EDITABLE_COLUMNS if c != "verification_status")


@dataclass
class ImportRow:
    line: int
    title: str
    status: str  # "ok" or "refused"
    message: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class ImportPreview:
    rows: list[ImportRow]
    ignored_columns: list[str]
    fatal_error: str = ""

    @property
    def ok_rows(self) -> list[ImportRow]:
        return [r for r in self.rows if r.status == "ok"]

    @property
    def refused_rows(self) -> list[ImportRow]:
        return [r for r in self.rows if r.status == "refused"]


def preview_publications_csv(db_path: Path | str, raw: bytes) -> ImportPreview:
    """Check a CSV file without saving anything."""
    if len(raw) > MAX_BYTES:
        return ImportPreview([], [], f"The file is larger than {MAX_BYTES // (1024 * 1024)} MB.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ImportPreview([], [], "The file must be UTF-8 encoded CSV (try saving it as 'CSV UTF-8').")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "title" not in [f.strip().lower() for f in reader.fieldnames]:
        return ImportPreview([], [], "The first row must be column names and include 'title'.")
    headers = {f: f.strip().lower() for f in reader.fieldnames}
    ignored = [f for f, h in headers.items() if h not in IMPORTABLE and h != "publication_code"]

    rows: list[ImportRow] = []
    seen_dois: dict[str, int] = {}
    existing_dois = {r["doi"]: r["publication_code"] for r in pubs.list_publications(db_path) if r["doi"]}
    for index, raw_row in enumerate(reader, start=2):  # line 1 is the header
        if len(rows) >= MAX_ROWS:
            return ImportPreview(rows, ignored, f"Only the first {MAX_ROWS} rows are read. Split the file.")
        mapped = {headers[k]: (v or "").strip() for k, v in raw_row.items() if k in headers}
        title = mapped.get("title", "")
        if not any(mapped.values()):
            continue  # skip completely blank lines
        data = {k: mapped[k] for k in IMPORTABLE if k in mapped}
        try:
            cleaned = pubs.validate_publication(data)
        except ValidationError as error:
            rows.append(ImportRow(index, title, "refused", str(error)))
            continue
        doi = cleaned["doi"]
        if doi and doi in seen_dois:
            rows.append(
                ImportRow(index, title, "refused", f"DOI repeated in this file (line {seen_dois[doi]}).")
            )
            continue
        if doi and doi in existing_dois:
            rows.append(ImportRow(index, title, "refused", f"DOI already recorded as {existing_dois[doi]}."))
            continue
        if doi:
            seen_dois[doi] = index
        cleaned["verification_status"] = "requires_verification"
        rows.append(ImportRow(index, title, "ok", "Ready to add", cleaned))
    return ImportPreview(rows, ignored)


def commit_import(db_path: Path | str, preview: ImportPreview) -> tuple[list[str], list[str]]:
    """Save every row that passed the checks.

    Returns (new codes, failure messages). A row can still fail here if its DOI was added to the
    library after the preview, so each row is saved on its own and failures are reported, not raised.
    """
    codes: list[str] = []
    failures: list[str] = []
    for row in preview.ok_rows:
        try:
            codes.append(pubs.create_publication(db_path, row.data))
        except (ValidationError, pubs.DuplicateDOIError) as error:
            failures.append(f"Line {row.line} ({row.title}): {error}")
    return codes, failures


TEMPLATE_HEADERS = (
    "title",
    "authors",
    "publication_year",
    "doi",
    "source_url",
    "journal_or_publisher",
    "publication_type",
    "category",
    "tags",
    "key_findings",
    "limitations",
)


def template_csv() -> str:
    """A header-only CSV the researcher can fill in."""
    buffer = io.StringIO()
    csv.writer(buffer).writerow(TEMPLATE_HEADERS)
    return buffer.getvalue()
