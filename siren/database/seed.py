"""Starter rows inserted on first run.

Every insert uses ``INSERT OR IGNORE`` so an existing row is never overwritten.
Seeded research projects are PROPOSED. Their labels say so, and the app must
never describe them as tested or established.
"""

from __future__ import annotations

import sqlite3

PROPOSED_PROJECTS: tuple[tuple[str, str, str], ...] = (
    (
        "SIREN-001",
        "The Hacker's Paradox",
        "Proposed hypothesis: technical cybersecurity expertise, confidence, and protective "
        "decision-making in digitally mediated interpersonal contexts. Untested.",
    ),
    (
        "SIREN-002",
        "The Cyberpsychology of Seduction",
        "Proposed research theme: digitally mediated interpersonal attraction, perceived trust, "
        "and security boundaries. Untested.",
    ),
    (
        "SIREN-003",
        "Artificial Affection",
        "Proposed research theme: AI-generated identities, digital intimacy, authenticity, and "
        "verification. Untested.",
    ),
    (
        "SIREN-004",
        "Emotional Privilege Escalation",
        "Proposed conceptual metaphor (not an established theory): inappropriate expansion of "
        "trust across security boundaries. Untested.",
    ),
    (
        "SIREN-005",
        "Patching the Human Attack Surface",
        "Proposed evaluation: defensive verification interventions and human-centered "
        "cybersecurity practices. Untested.",
    ),
)

DEFAULT_SETTINGS: tuple[tuple[str, str], ...] = (
    ("researcher_name", ""),
    ("theme", "dark"),
    ("synthetic_demo_mode", "on"),
    ("active_project_code", "SIREN-001"),
    ("export_include_local_paths", "off"),
)


def seed_defaults(connection: sqlite3.Connection) -> None:
    """Insert starter projects and settings that do not already exist."""
    for code, title, description in PROPOSED_PROJECTS:
        connection.execute(
            "INSERT OR IGNORE INTO research_projects (project_code, title, description, status) "
            "VALUES (?, ?, ?, 'proposed')",
            (code, title, description),
        )
    for key, value in DEFAULT_SETTINGS:
        connection.execute(
            "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
            (key, value),
        )
