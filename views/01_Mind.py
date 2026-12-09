"""SIREN Mind: publication library (Phase 2, publication records).

Theory library is on the Theories tab. Citation exports (BibTeX, RIS) and CSV import come later.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from siren.components.layout import apply_theme, render_empty_state, render_integrity_notice
from siren.config import load_config
from siren.models import vocabulary as v
from siren.security.files import safe_filename
from siren.services import citations
from siren.services import publication_import as pimport
from siren.services import publications as pubs
from siren.services import theories as theory_svc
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


THEORY_TEXT_FIELDS = {
    "category": ("Category", "For example: trust, deception, persuasion."),
    "description": ("Description", "What the concept claims, in your own words, with its source."),
    "cybersecurity_relevance": ("Cybersecurity relevance", "Your interpretation. Label it as such."),
    "research_gaps": ("Research gaps", "What the literature does not yet show."),
}


def _status_label(status: str) -> str:
    return theory_svc.STATUS_LABELS.get(status, status)


def _theory_form(key_prefix: str, defaults: dict[str, str]) -> dict[str, str] | None:
    """Draw the theory form. Returns the submitted raw values, or None when not submitted."""
    with st.form(f"{key_prefix}_form", clear_on_submit=False):
        name = st.text_input(
            "Theory name *", value=defaults.get("name", ""), max_chars=200, key=f"{key_prefix}_name"
        )
        status = st.selectbox(
            "Evidence status",
            list(v.THEORY_STATUSES),
            index=list(v.THEORY_STATUSES).index(defaults.get("theory_status", "proposed_hypothesis")),
            format_func=_status_label,
            key=f"{key_prefix}_status",
            help="Choose the label that matches the evidence you have checked. Do not overstate it.",
        )
        verification = st.selectbox(
            "Verification status",
            list(v.VERIFICATION_STATUSES),
            index=list(v.VERIFICATION_STATUSES).index(
                defaults.get("verification_status", "requires_verification")
            ),
            key=f"{key_prefix}_verif",
            help="Change to 'verified' only after you have checked the sources yourself.",
        )
        text_values: dict[str, str] = {}
        for field, (label, help_text) in THEORY_TEXT_FIELDS.items():
            text_values[field] = st.text_area(
                label,
                value=defaults.get(field, "") or "",
                help=help_text or None,
                height=80,
                key=f"{key_prefix}_{field}",
            )
        submitted = st.form_submit_button("Save theory", type="primary", key=f"{key_prefix}_submit")

    if not submitted:
        return None
    return {"name": name, "theory_status": status, "verification_status": verification, **text_values}


tab_library, tab_add, tab_theories, tab_import, tab_export = st.tabs(
    ["Library", "Add publication", "Theories", "Import", "Export"]
)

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

# --- Theories ----------------------------------------------------------------
with tab_theories:
    st.markdown(
        "Theories are concepts you are studying. The evidence status says how strong the support is. "
        "SIREN's own concepts are labeled as project concepts, never as established theory."
    )
    t_search = st.text_input("Search name, category, or description", key="theory_search")
    status_filter = st.selectbox(
        "Evidence status",
        ["(any)", *v.THEORY_STATUSES],
        format_func=lambda s: "(any)" if s == "(any)" else _status_label(s),
        key="theory_status_filter",
    )
    theory_rows = theory_svc.list_theories(
        config.db_path,
        search=t_search,
        theory_status="" if status_filter == "(any)" else status_filter,
    )

    st.caption(f"{len(theory_rows)} theory(ies) shown.")
    if not theory_rows:
        if theory_svc.list_theories(config.db_path):
            render_empty_state("No theories match these filters.", "Clear a filter to see more theories.")
        else:
            render_empty_state(
                "The theory library is empty.",
                "Add a theory below. Use the evidence status to show how well it is supported.",
            )
    else:
        theory_table = pd.DataFrame(theory_rows)[
            ["theory_code", "name", "category", "theory_status", "verification_status"]
        ]
        theory_table["theory_status"] = theory_table["theory_status"].map(_status_label)
        theory_table.columns = ["Code", "Name", "Category", "Evidence status", "Verification"]
        st.dataframe(theory_table, hide_index=True)

        chosen_theory_code = st.selectbox(
            "Open a theory", [r["theory_code"] for r in theory_rows], key="theory_open"
        )
        theory = theory_svc.get_theory_by_code(config.db_path, chosen_theory_code)
        if theory is not None:
            st.markdown(f"### {theory['theory_code']}: {theory['name']}")
            st.caption(
                f"Evidence status: **{_status_label(theory['theory_status'])}** · "
                f"Verification: {theory['verification_status']}"
            )
            st.write(f"**Description:** {theory['description'] or '_not recorded_'}")
            st.write(
                f"**Cybersecurity relevance (researcher interpretation):** "
                f"{theory['cybersecurity_relevance'] or '_not recorded_'}"
            )
            st.write(f"**Research gaps:** {theory['research_gaps'] or '_not recorded_'}")

            linked = theory_svc.publications_for_theory(config.db_path, theory["id"])
            st.markdown("**Linked publications**")
            if linked:
                for pub in linked:
                    st.write(f"- {pub['publication_code']}: {pub['title']}")
            else:
                st.write("_No publications linked yet._")

            linked_ids = {pub["id"] for pub in linked}
            library = pubs.list_publications(config.db_path)
            link_options = {
                f"{p['publication_code']}: {p['title']}": p["id"]
                for p in library
                if p["id"] not in linked_ids
            }
            link_col, unlink_col = st.columns(2)
            if link_options:
                with link_col:
                    pick = st.selectbox("Publication to link", list(link_options), key="theory_link_pick")
                    if st.button("Link publication", key=f"theory_link_{theory['id']}"):
                        theory_svc.link_publication(config.db_path, theory["id"], link_options[pick])
                        st.rerun()
            if linked:
                with unlink_col:
                    unlink_labels = {f"{p['publication_code']}: {p['title']}": p["id"] for p in linked}
                    unpick = st.selectbox(
                        "Publication to unlink", list(unlink_labels), key="theory_unlink_pick"
                    )
                    if st.button("Unlink publication", key=f"theory_unlink_{theory['id']}"):
                        theory_svc.unlink_publication(config.db_path, theory["id"], unlink_labels[unpick])
                        st.rerun()

            with st.expander("Edit this theory"):
                edited = _theory_form(f"theory_edit_{theory['id']}", _as_form_defaults(theory))
                if edited is not None:
                    try:
                        theory_svc.update_theory(config.db_path, theory["id"], edited)
                        st.success("Theory updated.")
                        st.rerun()
                    except (ValidationError, theory_svc.TheoryNotFoundError) as error:
                        st.error(str(error))

            with st.expander("Delete this theory"):
                st.warning("Deleting removes this theory and its publication links. Publications are kept.")
                theory_confirmed = st.checkbox(
                    "I understand this cannot be undone", key=f"theory_del_ok_{theory['id']}"
                )
                if st.button(
                    "Delete theory", disabled=not theory_confirmed, key=f"theory_del_{theory['id']}"
                ):
                    theory_svc.delete_theory(config.db_path, theory["id"])
                    st.success(f"{theory['theory_code']} deleted.")
                    st.rerun()

    st.divider()
    st.subheader("Add a theory")
    new_theory = _theory_form("theory_add", {})
    if new_theory is not None:
        try:
            code = theory_svc.create_theory(config.db_path, new_theory)
            st.success(f"Saved as {code}. Select it above to link publications.")
        except ValidationError as error:
            st.error(str(error))

# --- Import ------------------------------------------------------------------
with tab_import:
    st.markdown(
        "Upload a CSV of sources you have already read. Nothing is saved until you check the preview "
        "and confirm. Every imported record starts as **requires verification**, whatever the file says."
    )
    st.download_button(
        "Download CSV template",
        pimport.template_csv(),
        file_name=f"{safe_filename('siren_publication_template')}.csv",
        mime="text/csv",
    )
    uploaded = st.file_uploader("CSV file (2 MB or smaller)", type=["csv"], key="import_file")
    if uploaded is None:
        render_empty_state(
            "No file selected.", "Choose a CSV file to see a preview before anything is saved."
        )
    else:
        preview = pimport.preview_publications_csv(config.db_path, uploaded.getvalue())
        if preview.fatal_error:
            st.error(preview.fatal_error)
        else:
            if preview.ignored_columns:
                st.info("Ignored columns: " + ", ".join(preview.ignored_columns))
            c1, c2 = st.columns(2)
            c1.metric("Ready to add", len(preview.ok_rows))
            c2.metric("Refused", len(preview.refused_rows))

            if preview.ok_rows:
                st.markdown("**Rows that will be added**")
                st.dataframe(
                    pd.DataFrame(
                        [
                            {"Line": r.line, "Title": r.title, "DOI": r.data.get("doi", "")}
                            for r in preview.ok_rows
                        ]
                    ),
                    hide_index=True,
                )
            if preview.refused_rows:
                st.markdown("**Rows that will not be added**")
                st.dataframe(
                    pd.DataFrame(
                        [
                            {"Line": r.line, "Title": r.title, "Reason": r.message}
                            for r in preview.refused_rows
                        ]
                    ),
                    hide_index=True,
                )
            if not preview.rows:
                render_empty_state("The file has no data rows.", "Add one record per row under the header.")

            confirmed = st.checkbox(
                "I have checked these rows. I understand each one will be saved as requires verification.",
                key="import_confirm",
            )
            if st.button(
                f"Add {len(preview.ok_rows)} record(s)",
                type="primary",
                disabled=not (confirmed and preview.ok_rows),
                key="import_commit",
            ):
                codes, failures = pimport.commit_import(config.db_path, preview)
                st.success(
                    f"Added {len(codes)} record(s): {', '.join(codes)}" if codes else "No records added."
                )
                for failure in failures:
                    st.error(failure)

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

        st.divider()
        st.subheader("Citation files")
        st.write(
            "BibTeX and RIS hold the citation fields and a verification note. They do not include "
            "researcher notes."
        )
        all_records = pubs.list_publications(config.db_path)
        b1, b2 = st.columns(2)
        with b1:
            st.download_button(
                "Download BibTeX",
                citations.bibtex_library(all_records),
                file_name=f"{safe_filename('siren_publications')}.bib",
                mime="application/x-bibtex",
            )
        with b2:
            st.download_button(
                "Download RIS",
                citations.ris_library(all_records),
                file_name=f"{safe_filename('siren_publications')}.ris",
                mime="application/x-research-info-systems",
            )
