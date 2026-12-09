"""SIREN Identity: offline digital media evidence inspection (planned, Phase 4)."""

from siren.components.layout import render_planned_module

render_planned_module(
    title="SIREN Identity",
    phase="Phase 4 (Technical evidence laboratory)",
    purpose="Local inspection of image and text evidence files. It shows that perceived authenticity "
    "is not verified identity. File integrity does not establish identity authenticity, and "
    "metadata is evidence, not proof.",
    planned_features=[
        "Local upload with type and size validation (JPEG, PNG, WebP, JSON, plain text)",
        "SHA-256 (default) and SHA-512 hashing, dimensions, and metadata availability summary",
        "Comparison of original and modified files; evidence completeness report",
        "Optional C2PA provenance inspection, reporting clearly when the tool is missing",
    ],
)
