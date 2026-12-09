"""SIREN Intel: defensive threat intelligence database (planned, Phase 2)."""

from siren.components.layout import render_planned_module

render_planned_module(
    title="SIREN Intel",
    phase="Phase 2 (Research MVP)",
    purpose="Defensive case database of publicly documented relationship-based deception and "
    "cybercrime. Only documented facts are recorded, and interpretations are labeled as such.",
    planned_features=[
        "Case records following the full SIREN Intel schema",
        "ATT&CK technique mapping that separates documented from proposed mappings",
        "Timeline, category, technique, and evidence-confidence filters",
        "Source verification tracker and CSV, JSON, Markdown export",
    ],
)
