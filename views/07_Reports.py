"""SIREN Reports: research report and export center (planned, Phase 5)."""

from siren.components.layout import render_planned_module

render_planned_module(
    title="SIREN Reports",
    phase="Phase 5 (Defense and reporting)",
    purpose="Generate research reports. Sections without data are marked 'not completed', "
    "and reports never invent findings or citations.",
    planned_features=[
        "Eleven report types, from literature review to research limitations",
        "Markdown, CSV, JSON, and HTML export; PDF and charts where a local dependency is documented",
        "Every report states its synthetic-data designation, ethics status, and version",
    ],
)
