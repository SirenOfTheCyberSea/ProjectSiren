"""SIREN Intel: defensive case database of publicly documented cases (Phase 2).

Only facts you have checked in public sources belong here. Placeholder records (PH-) hold no details.
Records describe incidents and techniques. They never describe individuals' susceptibility or targets.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from siren.components.layout import apply_theme, render_empty_state, render_integrity_notice
from siren.config import load_config
from siren.models import vocabulary as v
from siren.security.files import safe_filename
from siren.services import intel
from siren.validation.validators import ValidationError

config = load_config()
apply_theme()

st.title("SIREN Intel: documented cases")
render_integrity_notice()
st.caption(
    "Only facts you have checked in public sources. Interpretations are labeled as your own. "
    "Placeholder records (PH-) contain no details and are not counted as cases."
)

CASE_TEXT_FIELDS = {
    "threat_actor": ("Threat actor (as publicly named)", "Use the source's wording. Do not guess."),
    "affected_asset_category": (
        "Affected asset category",
        "General category only, for example: email accounts.",
    ),
    "public_summary": ("Public summary", "What the source reports, in your own words."),
    "documented_behavior": ("Documented behaviour", "The techniques and steps the source describes."),
    "documented_impact": ("Documented impact", "Impact the source reports. Leave blank if not reported."),
    "researcher_interpretation": (
        "Researcher interpretation",
        "Your analysis. It is labeled as interpretation everywhere it appears.",
    ),
    "defensive_controls": ("Defensive controls", "Controls that would have reduced the risk."),
    "research_limitations": ("Research limitations", "What this record cannot tell you."),
    "source_publication_date": ("Source publication date", "As stated by the source."),
    "date_verified": ("Date you verified the sources", "YYYY-MM-DD, when you last checked them."),
}
CASE_URL_FIELDS = {
    "primary_source_url": "Primary source URL (http or https)",
    "secondary_source_url": "Secondary source URL (http or https)",
}


def _defaults(record: dict | None) -> dict[str, str]:
    if record is None:
        return {}
    return {key: "" if record.get(key) is None else str(record.get(key)) for key in record}


def _category_options(current: str) -> list[str]:
    """Controlled categories, plus the record's own category so an existing value can always be shown."""
    options = list(v.INCIDENT_CATEGORIES)
    if current and current not in options:
        options.append(current)
    return ["", *options]


def _case_form(key_prefix: str, defaults: dict[str, str]) -> dict[str, str] | None:
    """Draw the case form. Returns the submitted raw values, or None when not submitted."""
    with st.form(f"{key_prefix}_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            case_name = st.text_input(
                "Case name *", value=defaults.get("case_name", ""), max_chars=200, key=f"{key_prefix}_name"
            )
            incident_year = st.text_input(
                "Incident year",
                value=defaults.get("incident_year", "") or "",
                help="Four digits, from the source. Leave blank if the source does not say.",
                key=f"{key_prefix}_year",
            )
            category_options = _category_options(defaults.get("incident_category", ""))
            incident_category = st.selectbox(
                "Incident category",
                category_options,
                index=category_options.index(defaults.get("incident_category", "")),
                format_func=lambda c: c or "(none)",
                key=f"{key_prefix}_category",
            )
        with c2:
            attribution = st.selectbox(
                "Attribution confidence",
                list(v.ATTRIBUTION_CONFIDENCE),
                index=list(v.ATTRIBUTION_CONFIDENCE).index(defaults.get("attribution_confidence", "none")),
                key=f"{key_prefix}_attr",
            )
            evidence = st.selectbox(
                "Evidence confidence",
                list(v.EVIDENCE_CONFIDENCE),
                index=list(v.EVIDENCE_CONFIDENCE).index(defaults.get("evidence_confidence", "unverified")),
                key=f"{key_prefix}_evidence",
            )
            verification = st.selectbox(
                "Verification status",
                list(v.VERIFICATION_STATUSES),
                index=list(v.VERIFICATION_STATUSES).index(
                    defaults.get("verification_status", "requires_verification")
                ),
                help="Change to 'verified' only after you have checked the sources yourself.",
                key=f"{key_prefix}_verif",
            )

        text_values: dict[str, str] = {}
        for field, (label, help_text) in CASE_TEXT_FIELDS.items():
            text_values[field] = st.text_area(
                label,
                value=defaults.get(field, "") or "",
                help=help_text,
                height=80,
                key=f"{key_prefix}_{field}",
            )
        url_values: dict[str, str] = {}
        for field, label in CASE_URL_FIELDS.items():
            url_values[field] = st.text_input(
                label, value=defaults.get(field, "") or "", key=f"{key_prefix}_{field}"
            )

        submitted = st.form_submit_button("Save case", type="primary", key=f"{key_prefix}_submit")

    if not submitted:
        return None
    return {
        "case_name": case_name,
        "incident_year": incident_year,
        "incident_category": incident_category,
        "attribution_confidence": attribution,
        "evidence_confidence": evidence,
        "verification_status": verification,
        **text_values,
        **url_values,
    }


tab_cases, tab_timeline, tab_techniques, tab_export = st.tabs(["Cases", "Timeline", "Techniques", "Export"])

all_cases = intel.list_cases(config.db_path)
real_cases = [c for c in all_cases if not c["case_code"].startswith("PH-")]

# --- Cases -------------------------------------------------------------------------
with tab_cases:
    m1, m2, m3 = st.columns(3)
    m1.metric("Documented cases", len(real_cases))
    m2.metric("Placeholders", len(all_cases) - len(real_cases), help="Placeholders hold no details.")
    m3.metric("Techniques in reference list", len(intel.list_techniques(config.db_path)))

    categories_in_use = sorted({c["incident_category"] for c in all_cases if c["incident_category"]})
    f1, f2, f3 = st.columns([2, 1, 1])
    with f1:
        search = st.text_input("Search name, actor, summary, or behaviour", key="intel_search")
    with f2:
        category_filter = st.selectbox("Category", ["(any)", *categories_in_use], key="intel_category")
    with f3:
        evidence_filter = st.selectbox(
            "Evidence confidence",
            ["(any)", *v.EVIDENCE_CONFIDENCE],
            key="intel_evidence",
        )

    cases = intel.list_cases(
        config.db_path,
        search=search,
        incident_category="" if category_filter == "(any)" else category_filter,
        evidence_confidence="" if evidence_filter == "(any)" else evidence_filter,
    )
    st.caption(f"{len(cases)} record(s) shown.")
    if not cases:
        if all_cases:
            render_empty_state("No records match these filters.", "Clear a filter to see more records.")
        else:
            render_empty_state("No cases yet.", "Add a case below once you have checked its public sources.")
    else:
        table = pd.DataFrame(cases)[
            [
                "case_code",
                "case_name",
                "incident_year",
                "incident_category",
                "evidence_confidence",
                "verification_status",
            ]
        ]
        table.columns = ["Code", "Case", "Year", "Category", "Evidence", "Verification"]
        st.dataframe(table, hide_index=True)

        case_labels = {f"{c['case_code']}: {c['case_name']}": c["id"] for c in cases}
        chosen = st.selectbox("Open a record", list(case_labels), key="intel_open")
        case = next(c for c in cases if c["id"] == case_labels[chosen])

        st.markdown(f"### {case['case_code']}: {case['case_name']}")
        if case["case_code"].startswith("PH-"):
            st.warning(
                "Placeholder. No details have been entered. Replace it with checked facts, or delete it."
            )
        st.caption(
            f"Year: {case['incident_year'] or 'not recorded'} · Category: "
            f"{case['incident_category'] or 'none'} · Evidence: {case['evidence_confidence']} · "
            f"Attribution: {case['attribution_confidence']} · Verification: {case['verification_status']}"
        )
        for field, label in (
            ("threat_actor", "Threat actor"),
            ("public_summary", "Public summary"),
            ("documented_behavior", "Documented behaviour"),
            ("documented_impact", "Documented impact"),
            ("affected_asset_category", "Affected asset category"),
        ):
            if case[field]:
                st.write(f"**{label}:** {case[field]}")
        if case["researcher_interpretation"]:
            st.write(
                f"**Researcher interpretation (not a documented fact):** {case['researcher_interpretation']}"
            )
        if case["defensive_controls"]:
            st.write(f"**Defensive controls:** {case['defensive_controls']}")
        for field, label in (
            ("primary_source_url", "Primary source"),
            ("secondary_source_url", "Secondary source"),
        ):
            if case[field]:
                st.text(f"{label}: {case[field]}")
        if case["date_verified"]:
            st.caption(f"Sources last verified: {case['date_verified']}")

        st.markdown("**ATT&CK techniques**")
        linked = intel.techniques_for_case(config.db_path, case["id"])
        if linked:
            st.dataframe(
                pd.DataFrame(linked).rename(
                    columns={
                        "technique_id": "Technique",
                        "name": "Name",
                        "mapping_status": "Mapping",
                        "evidence_note": "Evidence note",
                    }
                ),
                hide_index=True,
            )
        else:
            st.write("_No techniques mapped yet._")

        reference = intel.list_techniques(config.db_path)
        technique_labels = {f"{t['technique_id']}: {t['name']}": t["technique_id"] for t in reference}
        with st.expander("Map a technique"):
            st.caption(
                "A 'documented' mapping needs an evidence note naming the public source. "
                "Without one, save it as 'proposed'."
            )
            tech_choice = st.selectbox("Technique", list(technique_labels), key=f"map_tech_{case['id']}")
            mapping = st.selectbox("Mapping status", list(v.MAPPING_STATUSES), key=f"map_status_{case['id']}")
            evidence_note = st.text_area("Evidence note", key=f"map_note_{case['id']}", height=80)
            if st.button("Save mapping", key=f"map_btn_{case['id']}"):
                try:
                    intel.link_technique(
                        config.db_path, case["id"], technique_labels[tech_choice], mapping, evidence_note
                    )
                    st.success("Mapping saved.")
                    st.rerun()
                except (ValidationError, intel.CaseNotFoundError) as error:
                    st.error(str(error))

        if linked:
            with st.expander("Remove a technique mapping"):
                remove_labels = {f"{t['technique_id']}: {t['name']}": t["technique_id"] for t in linked}
                remove_choice = st.selectbox(
                    "Technique to remove", list(remove_labels), key=f"unmap_{case['id']}"
                )
                if st.button("Remove mapping", key=f"unmap_btn_{case['id']}"):
                    intel.unlink_technique(config.db_path, case["id"], remove_labels[remove_choice])
                    st.rerun()

        with st.expander("Edit this record"):
            edited = _case_form(f"case_edit_{case['id']}", _defaults(case))
            if edited is not None:
                try:
                    intel.update_case(config.db_path, case["id"], edited)
                    st.success("Record updated.")
                    st.rerun()
                except (ValidationError, intel.CaseNotFoundError) as error:
                    st.error(str(error))

        with st.expander("Delete this record"):
            st.warning("Deleting removes this record and its technique mappings.")
            confirmed = st.checkbox("I understand this cannot be undone", key=f"case_del_ok_{case['id']}")
            if st.button("Delete record", disabled=not confirmed, key=f"case_del_{case['id']}"):
                intel.delete_case(config.db_path, case["id"])
                st.success("Record deleted.")
                st.rerun()

    st.divider()
    st.subheader("Add a case")
    new_case = _case_form("case_add", {})
    if new_case is not None:
        try:
            code = intel.create_case(config.db_path, new_case)
            st.success(f"Saved as {code}.")
        except ValidationError as error:
            st.error(str(error))

# --- Timeline ----------------------------------------------------------------------
with tab_timeline:
    st.write("Records with a recorded incident year, oldest first. Placeholders are marked.")
    dated = intel.timeline(config.db_path)
    if not dated:
        render_empty_state("No dated records yet.", "Add an incident year to a case to see it here.")
    else:
        timeline_table = pd.DataFrame(dated)[
            ["incident_year", "case_code", "case_name", "incident_category", "evidence_confidence"]
        ]
        timeline_table.columns = ["Year", "Code", "Case", "Category", "Evidence"]
        st.dataframe(timeline_table, hide_index=True)

# --- Techniques --------------------------------------------------------------------
with tab_techniques:
    st.warning(
        "Reference labels only. Check each technique against the MITRE ATT&CK site before relying on it."
    )
    reference_table = pd.DataFrame(intel.list_techniques(config.db_path))
    if reference_table.empty:
        render_empty_state("No techniques in the reference list.", "The list ships with SIREN.")
    else:
        reference_table = reference_table[["technique_id", "name", "tactic"]]
        reference_table.columns = ["ID", "Technique", "Tactic"]
        st.dataframe(reference_table, hide_index=True)

# --- Export ------------------------------------------------------------------------
with tab_export:
    st.write("Download every record, including placeholders (marked PH-). Check the notes before sharing.")
    if not all_cases:
        render_empty_state("Nothing to export yet.", "Add a case first.")
    else:
        e1, e2 = st.columns(2)
        with e1:
            st.download_button(
                "Download CSV",
                intel.export_cases_csv(config.db_path),
                file_name=f"{safe_filename('siren_intel_cases')}.csv",
                mime="text/csv",
            )
        with e2:
            st.download_button(
                "Download JSON",
                intel.export_cases_json(config.db_path),
                file_name=f"{safe_filename('siren_intel_cases')}.json",
                mime="application/json",
            )
