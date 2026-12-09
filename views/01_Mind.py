"""SIREN Mind: publication library (Phase 2, publication records).

Theory library and citation exports (BibTeX, RIS) come in later steps.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from siren.components.layout import apply_theme, render_empty_state, render_integrity_notice
from siren.config import load_config
from siren.models import vocabulary as v
from siren.security.files import safe_filename
from siren.services import publications as pubs
from siren.validation.validators import ValidationError

config = load_config()
apply_theme()

st.title("SIREN Mind: publication library")
render_integrity_notice()
st.caption(
    "Every record starts as **requires verification**. Only you can mark a citation as verified, "
    "and only after checking the source. Popular literature is not peer-reviewed evidence."
)

FORM_TEXT_FIELDS = {
    "authors": ("Authors", "Names as they appear in the source."),
    "journal_or_publisher": ("Journal or publisher", ""),
    "publication_type": ("Publication type", "For example: journal article, book, preprint."),
    "category": ("Research category", "For example: cyberpsychology, social engineering."),
    "research_question": ("Research question", ""),
    "methodology": ("Research methodology", "Design, sample, and measures as reported."),
    "key_findings": ("Key findings", "Summarize what the source reports, in your own words."),
    "limitations": ("Limitations", "Limitations the source states, plus your own."),
    "cybersecurity_relevance": ("Cybersecurity relevance", "Your interpretation. Label it as such."),
    "researcher_notes": ("Researcher notes", "Private notes. Not shown in summaries."),
}


def _as_form_defaults(record: dict | None) -> dict[str, str]:
    """Convert a stored record to text values for the form fields."""
    if record is None:
        return {}
    return {key: "" if record.get(key) is None else str(record.get(key)) for key in record}


def _publication_form(key_prefix: str, defaults: dict[str, str]) -> dict[str, str] | None:
    """Draw the form. Returns the submitted raw values, or None when not submitted."""
    with st.form(f"{key_prefix}_form", clear_on_submit=False):
        left, right = st.columns(2)
        with left:
            title = st.text_input(
                "Title *", value=defaults.get("title", ""), max_chars=500, key=f"{key_prefix}_title"
            )
            year = st.text_input(
                "Publication year",
                value=defaults.get("publication_year", ""),
                help="Four digits, for example 2019.",
                key=f"{key_prefix}_year",
            )
            doi = st.text_input(
                "DOI",
                value=defaults.get("doi", "") or "",
                help="For example 10.1000/xyz123. Duplicates are refused.",
                key=f"{key_prefix}_doi",
            )
            source_url = st.text_input(
                "Source URL", value=defaults.get("source_url", "") or "", help="http or https only."
            )
            sample = st.text_input(
                "Sample size",
                value=defaults.get("sample_size", "") or "",
                help="Whole number, as reported by the source.",
            )
            tags = st.text_input(
                "Tags",
                value=defaults.get("tags", "") or "",
                help="Comma-separated, for example: trust, deception.",
            )
        with right:
            peer = st.selectbox(
                "Peer-review status",
                v.PEER_REVIEW_STATUSES,
                index=v.PEER_REVIEW_STATUSES.index(defaults.get("peer_review_status", "unknown")),
            )
            reading = st.selectbox(
                "Reading status",
                v.READING_STATUSES,
                index=v.READING_STATUSES.index(defaults.get("reading_status", "to_read")),
            )
            verification = st.selectbox(
                "Verification status",
                v.VERIFICATION_STATUSES,
                index=v.VERIFICATION_STATUSES.index(
                    defaults.get("verification_status", "requires_verification")
                ),
                help="Change to 'verified' only after you have checked the source yourself.",
            )

        text_values: dict[str, str] = {}
        for field, (label, help_text) in FORM_TEXT_FIELDS.items():
            text_values[field] = st.text_area(
                label, value=defaults.get(field, "") or "", help=help_text or None, height=80
            )

        submitted = st.form_submit_button("Save record", type="primary", key=f"{key_prefix}_submit")

    if not submitted:
        return None
    return {
        "title": title,
        "publication_year": year,
        "doi": doi,
        "source_url": source_url,
        "sample_size": sample,
        "tags": tags,
        "peer_review_status": peer,
        "reading_status": reading,
        "verification_status": verification,
        **text_values,
    }


tab_library, tab_add, tab_export = st.tabs(["Library", "Add publication", "Export"])

# --- Library -----------------------------------------------------------------
with tab_library:
    categories = pubs.list_categories(config.db_path)
    f1, f2, f3, f4 = st.columns([2, 1, 1, 1])
    with f1:
        search = st.text_input("Search title, authors, findings, or tags", key="mind_search")
    with f2:
        year_range = st.text_input("Years (from-to)", key="mind_years", placeholder="e.g. 2015-2024")
    with f3:
        category = st.selectbox("Category", ["(any)", *categories], key="mind_category")
    with f4:
        verification = st.selectbox("Verification", ["(any)", *v.VERIFICATION_STATUSES], key="mind_verif")

    year_from = year_to = None
    filter_error = None
    if year_range.strip():
        try:
            parts = [p.strip() for p in year_range.split("-")]
            year_from = int(parts[0]) if parts[0] else None
            year_to = int(parts[1]) if len(parts) > 1 and parts[1] else year_from
        except (ValueError, IndexError):
            filter_error = "Use the form 2015-2024, or a single year such as 2019."

    if filter_error:
        st.error(filter_error)
        records: list[dict] = []
    else:
        records = pubs.list_publications(
            config.db_path,
            search=search,
            year_from=year_from,
            year_to=year_to,
            category="" if category == "(any)" else category,
            verification_status="" if verification == "(any)" else verification,
        )

    st.caption(f"{len(records)} record(s) shown.")
    if not records:
        if pubs.list_publications(config.db_path):
            render_empty_state("No publications match these filters.", "Clear a filter to see more records.")
        else:
            render_empty_state(
                "The publication library is empty.",
                "Use the Add publication tab to record a source you have read. Do not add unchecked sources.",
            )
    else:
        table = pd.DataFrame(records)[
            [
                "publication_code",
                "title",
                "authors",
                "publication_year",
                "category",
                "peer_review_status",
                "verification_status",
                "reading_status",
                "tags",
            ]
        ]
        table.columns = [
            "Code",
            "Title",
            "Authors",
            "Year",
            "Category",
            "Peer review",
            "Verification",
            "Reading",
            "Tags",
        ]
        st.dataframe(table, hide_index=True)

        codes = [r["publication_code"] for r in records]
        chosen_code = st.selectbox("Open a record", codes, key="mind_open")
        record = pubs.get_publication_by_code(config.db_path, chosen_code)
        if record is not None:
            st.markdown(f"### {record['publication_code']}: {record['title']}")
            st.caption(
                f"Added {record['created_at']} · last modified {record['updated_at']} · "
                f"DOI: {record['doi'] or 'none'}"
            )
            st.write(f"**Key findings:** {record['key_findings'] or '_not recorded_'}")
            st.write(f"**Limitations:** {record['limitations'] or '_not recorded_'}")
            st.write(
                f"**Cybersecurity relevance (researcher interpretation):** "
                f"{record['cybersecurity_relevance'] or '_not recorded_'}"
            )

            with st.expander("Edit this record"):
                updated = _publication_form(f"edit_{record['id']}", _as_form_defaults(record))
                if updated is not None:
                    try:
                        pubs.update_publication(config.db_path, record["id"], updated)
                        st.success("Record updated.")
                        st.rerun()
                    except (ValidationError, pubs.PublicationNotFoundError) as error:
                        st.error(str(error))

            with st.expander("Delete this record"):
                st.warning("Deleting removes this record permanently. Export a backup first if you need one.")
                confirmed = st.checkbox("I understand this cannot be undone", key=f"del_ok_{record['id']}")
                if st.button("Delete record", disabled=not confirmed, key=f"del_{record['id']}"):
                    pubs.delete_publication(config.db_path, record["id"])
                    st.success(f"{record['publication_code']} deleted.")
                    st.rerun()

# --- Add ---------------------------------------------------------------------
with tab_add:
    st.markdown(
        "Record only sources you have read or checked. Leave verification as "
        "**requires verification** until you have confirmed the details."
    )
    new_values = _publication_form("add", {})
    if new_values is not None:
        try:
            code = pubs.create_publication(config.db_path, new_values)
            st.success(f"Saved as {code}. Find it in the Library tab.")
        except (ValidationError, pubs.DuplicateDOIError) as error:
            st.error(str(error))

# --- Export ------------------------------------------------------------------
with tab_export:
    st.write(
        "Download the whole library. Exports include your researcher notes, so check them before sharing."
    )
    if not pubs.list_publications(config.db_path):
        render_empty_state("Nothing to export yet.", "Add publications first.")
    else:
        csv_text = pubs.export_publications_csv(config.db_path)
        json_text = pubs.export_publications_json(config.db_path)
        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "Download CSV",
                csv_text,
                file_name=f"{safe_filename('siren_publications')}.csv",
                mime="text/csv",
            )
        with c2:
            st.download_button(
                "Download JSON",
                json_text,
                file_name=f"{safe_filename('siren_publications')}.json",
                mime="application/json",
            )
