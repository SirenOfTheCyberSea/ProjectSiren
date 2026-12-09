"""SIREN Analytics: data import, statistics, and charts (planned, Phase 3)."""

from siren.components.layout import render_planned_module

render_planned_module(
    title="SIREN Analytics",
    phase="Phase 3 (Behavioral research and analytics)",
    purpose="Import, validate, describe, and test research data. Statistical significance is never "
    "presented as practical importance, and correlations are never presented as causation.",
    planned_features=[
        "CSV, JSON, SQLite, and synthetic dataset import with validation and cleaning previews",
        "Descriptive statistics, confidence intervals, and grouped summaries",
        "Chi-square, Fisher's exact, Mann-Whitney U, Kruskal-Wallis, Spearman, and more",
        "Multiple-comparison adjustment and charts with synthetic-data watermarks",
    ],
)
