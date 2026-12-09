"""SIREN Research Journal: notes, tasks, and milestones (planned, Phase 2)."""

from siren.components.layout import render_planned_module

render_planned_module(
    title="SIREN Research Journal",
    phase="Phase 2 (Research MVP)",
    purpose="A workspace for research notes, questions, hypotheses, and task tracking. "
    "The starter roadmap will be editable and will contain no fictional completed tasks.",
    planned_features=[
        "Daily notes, research questions, hypotheses, gaps, and analysis decisions",
        "Task tracker with status, priority, due dates, and milestones",
        "Search, tags, and Obsidian-compatible Markdown export",
    ],
)
