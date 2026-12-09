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
    seed_starter_content(connection)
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


# ---------------------------------------------------------------------------------------------
# Starter content added in Phase 2. Each group is inserted once; a flag in app_settings records
# that it was done, so a record the researcher deletes is never silently re-created.
# ---------------------------------------------------------------------------------------------

# Introductory theory records. Descriptions are short and neutral; each must be checked against
# the primary literature before it is cited (verification_status = requires_verification).
INTRO_THEORIES: tuple[tuple[str, str, str, str, str], ...] = (
    (
        "THY-001",
        "Online Disinhibition Effect",
        "Cyberpsychology",
        "established_concept",
        "People often express themselves more openly, or more harshly, online than face to face. "
        "Suler (2004) describes factors such as anonymity and reduced visibility.",
    ),
    (
        "THY-002",
        "Hyperpersonal Communication Model",
        "Cyberpsychology",
        "established_concept",
        "Walther (1996) proposed that computer-mediated communication can make self-presentation more "
        "selective and perceptions of the other person more idealized.",
    ),
    (
        "THY-003",
        "Social Penetration Theory",
        "Social psychology",
        "established_concept",
        "Altman and Taylor (1973) describe relationships developing through gradual self-disclosure, "
        "across breadth and depth of topics.",
    ),
    (
        "THY-004",
        "Attachment Theory",
        "Developmental and relationship psychology",
        "established_concept",
        "Describes emotional bonds and attachment styles. Later research applied it to adult romantic "
        "relationships. Definitions and measures vary across studies.",
    ),
    (
        "THY-005",
        "Halo Effect",
        "Social cognition",
        "established_concept",
        "A positive impression in one area shapes judgments in other, unrelated areas (Thorndike, 1920).",
    ),
    (
        "THY-006",
        "Confirmation Bias",
        "Cognitive psychology",
        "established_concept",
        "The tendency to seek, interpret, and remember information that supports existing beliefs.",
    ),
    (
        "THY-007",
        "Cognitive Dissonance",
        "Social psychology",
        "established_concept",
        "Discomfort from holding conflicting beliefs or behaviours. People often reduce it by changing "
        "beliefs or justifications (Festinger, 1957).",
    ),
    (
        "THY-008",
        "Reciprocity",
        "Social psychology",
        "established_concept",
        "A social norm in which people feel obliged to return favours or kindness (Gouldner, 1960).",
    ),
    (
        "THY-009",
        "Social Identity Theory",
        "Intergroup psychology",
        "established_concept",
        "A person's self-concept draws on group membership, which shapes in-group trust (Tajfel and Turner, 1979).",
    ),
    (
        "THY-010",
        "Romantic Idealization",
        "Relationship psychology",
        "proposed_hypothesis",
        "Seeing a romantic partner or prospect as more ideal than their actual characteristics. Definitions and "
        "evidence vary; check the specific literature before use.",
    ),
    (
        "THY-011",
        "Parasocial Relationships",
        "Media psychology",
        "established_concept",
        "One-sided emotional bonds with media figures, first described by Horton and Wohl (1956).",
    ),
    (
        "THY-012",
        "Anthropomorphism",
        "Human-computer interaction",
        "established_concept",
        "Attributing human traits, intentions, or emotions to non-human agents, including software and AI systems.",
    ),
    (
        "THY-013",
        "Theory of Planned Behavior",
        "Behavioral psychology",
        "established_concept",
        "Intentions are shaped by attitudes, subjective norms, and perceived behavioural control (Ajzen, 1991).",
    ),
    (
        "THY-014",
        "Optimism Bias",
        "Cognitive psychology",
        "established_concept",
        "The tendency to believe one is less likely than others to experience negative events.",
    ),
    (
        "THY-015",
        "Self-Disclosure",
        "Social psychology",
        "established_concept",
        "Sharing personal information with others. Its amount and timing affect how relationships develop.",
    ),
    (
        "THY-016",
        "Interpersonal Trust",
        "Social psychology",
        "established_concept",
        "Willingness to be vulnerable to another person, based on expectations about their intentions and competence. "
        "Trust in a person is not the same as verification of their identity.",
    ),
    (
        "THY-017",
        "Security Self-Efficacy",
        "Human factors",
        "established_concept",
        "Confidence in one's ability to carry out protective security behaviours. Built on Bandura's self-efficacy "
        "construct; security-specific measures vary.",
    ),
)

# Foundational references. Only bibliographic details the author is confident of are entered.
# Every record stays "requires verification": check the DOI, pages, and edition before citing.
INTRO_REFERENCES: tuple[dict[str, str | int | None], ...] = (
    {
        "code": "REF-001",
        "title": "The online disinhibition effect",
        "authors": "John Suler",
        "year": 2004,
        "venue": "CyberPsychology & Behavior",
        "type": "journal article",
        "peer": "peer_reviewed",
        "category": "cyberpsychology",
        "theory": "THY-001",
    },
    {
        "code": "REF-002",
        "title": "Computer-mediated communication: Impersonal, interpersonal, and hyperpersonal interaction",
        "authors": "Joseph B. Walther",
        "year": 1996,
        "venue": "Communication Research",
        "type": "journal article",
        "peer": "peer_reviewed",
        "category": "cyberpsychology",
        "theory": "THY-002",
    },
    {
        "code": "REF-003",
        "title": "Social penetration: The development of interpersonal relationships",
        "authors": "Irwin Altman; Dalmas A. Taylor",
        "year": 1973,
        "venue": "Holt, Rinehart and Winston",
        "type": "book",
        "peer": "unknown",
        "category": "social psychology",
        "theory": "THY-003",
    },
    {
        "code": "REF-004",
        "title": "A theory of cognitive dissonance",
        "authors": "Leon Festinger",
        "year": 1957,
        "venue": "Stanford University Press",
        "type": "book",
        "peer": "unknown",
        "category": "social psychology",
        "theory": "THY-007",
    },
    {
        "code": "REF-005",
        "title": "The theory of planned behavior",
        "authors": "Icek Ajzen",
        "year": 1991,
        "venue": "Organizational Behavior and Human Decision Processes",
        "type": "journal article",
        "peer": "peer_reviewed",
        "category": "behavioral psychology",
        "theory": "THY-013",
    },
    {
        "code": "REF-006",
        "title": "Mass communication and para-social interaction",
        "authors": "Donald Horton; R. Richard Wohl",
        "year": 1956,
        "venue": "Psychiatry",
        "type": "journal article",
        "peer": "peer_reviewed",
        "category": "media psychology",
        "theory": "THY-011",
    },
    {
        "code": "REF-007",
        "title": "The art of seduction",
        "authors": "Robert Greene",
        "year": None,
        "venue": "Publisher and edition to be confirmed",
        "type": "book",
        "peer": "popular_literature",
        "category": "popular literature",
        "theory": None,
    },
)

# MITRE ATT&CK reference techniques. Names are reference labels only; check attack.mitre.org before relying on them.
ATTACK_TECHNIQUES: tuple[tuple[str, str, str], ...] = (
    ("T1566", "Phishing", "Initial Access"),
    ("T1598", "Phishing for Information", "Reconnaissance"),
    ("T1656", "Impersonation", "Defense Evasion"),
    ("T1585", "Establish Accounts", "Resource Development"),
    ("T1586", "Compromise Accounts", "Resource Development"),
)

# Placeholders for publicly documented case types. They contain no incident details.
# PH-001 (a placeholder titled with a personal name) was removed by the owner's decision. Existing databases
# lose it through the remove_ph001_v1 step in seed_defaults. Codes PH-002 to PH-005 keep their numbers.
INTEL_PLACEHOLDERS: tuple[tuple[str, str, str], ...] = (
    ("PH-002", "CURIUM (placeholder)", "Cyberespionage"),
    ("PH-003", "Publicly documented romance fraud (placeholder)", "Romance fraud"),
    ("PH-004", "Publicly documented AI impersonation incidents (placeholder)", "AI impersonation"),
    (
        "PH-005",
        "Publicly documented professional identity deception (placeholder)",
        "Professional identity deception",
    ),
)

PLACEHOLDER_SUMMARY = (
    "PLACEHOLDER. No details have been entered. Add only facts you have checked in primary public "
    "sources, and record their dates and URLs."
)

STARTER_ROADMAP: tuple[tuple[str, str, str], ...] = (
    (
        "Review and edit this starter roadmap",
        "Replace or remove any task that does not fit your plan.",
        "high",
    ),
    (
        "Choose the first set of literature to read",
        "Select sources from the library, then verify each one.",
        "high",
    ),
    (
        "Write the first research question for SIREN-001",
        "Refine the proposed hypothesis into a testable question.",
        "medium",
    ),
    (
        "Draft the ethics checklist content for SIREN-001",
        "Check items against your institution's ethics process.",
        "medium",
    ),
    (
        "Confirm the public incidents to document",
        "Find primary sources for each case before adding details.",
        "medium",
    ),
    (
        "Decide the synthetic data seed policy",
        "Record the seed and generator version in the dataset metadata.",
        "low",
    ),
    (
        "Plan clean-install tests on macOS, Kali Linux, and Windows",
        "Follow docs/installation.md on each system.",
        "medium",
    ),
)


def _flag_set(connection: sqlite3.Connection, key: str) -> bool:
    row = connection.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
    return row is not None and row[0] == "done"


def _mark_done(connection: sqlite3.Connection, key: str) -> None:
    connection.execute(
        "INSERT INTO app_settings (key, value) VALUES (?, 'done') "
        "ON CONFLICT(key) DO UPDATE SET value = 'done'",
        (key,),
    )


def seed_starter_content(connection: sqlite3.Connection) -> None:
    """Insert Phase 2 starter records, each group only once."""
    if not _flag_set(connection, "seed_theories_v1"):
        for code, name, category, status, description in INTRO_THEORIES:
            connection.execute(
                "INSERT OR IGNORE INTO psychological_theories (theory_code, name, category, description, "
                "theory_status, cybersecurity_relevance, verification_status) "
                "VALUES (?, ?, ?, ?, ?, '', 'requires_verification')",
                (code, name, category, description, status),
            )
        for ref in INTRO_REFERENCES:
            connection.execute(
                "INSERT OR IGNORE INTO research_publications (publication_code, title, authors, publication_year, "
                "journal_or_publisher, publication_type, peer_review_status, category, researcher_notes, "
                "verification_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'requires_verification')",
                (
                    ref["code"],
                    ref["title"],
                    ref["authors"],
                    ref["year"],
                    ref["venue"],
                    ref["type"],
                    ref["peer"],
                    ref["category"],
                    "Entered as a starter reference. Check the publisher, DOI, and page details before citing.",
                ),
            )
            if ref["theory"]:
                connection.execute(
                    "INSERT OR IGNORE INTO publication_theory_links (publication_id, theory_id) "
                    "SELECT p.id, t.id FROM research_publications p, psychological_theories t "
                    "WHERE p.publication_code = ? AND t.theory_code = ?",
                    (ref["code"], ref["theory"]),
                )
        _mark_done(connection, "seed_theories_v1")

    if not _flag_set(connection, "seed_attack_v1"):
        for technique_id, name, tactic in ATTACK_TECHNIQUES:
            connection.execute(
                "INSERT OR IGNORE INTO attack_techniques (technique_id, name, tactic, description) "
                "VALUES (?, ?, ?, 'Reference label. Verify against the MITRE ATT&CK site.')",
                (technique_id, name, tactic),
            )
        _mark_done(connection, "seed_attack_v1")

    if not _flag_set(connection, "seed_intel_placeholders_v1"):
        for code, name, category in INTEL_PLACEHOLDERS:
            connection.execute(
                "INSERT OR IGNORE INTO threat_cases (case_code, case_name, incident_category, public_summary, "
                "verification_status) VALUES (?, ?, ?, ?, 'requires_verification')",
                (code, name, category, PLACEHOLDER_SUMMARY),
            )
        _mark_done(connection, "seed_intel_placeholders_v1")

    if not _flag_set(connection, "remove_ph001_v1"):
        # Delete the removed placeholder only if it is still exactly as seeded. Any record the researcher
        # has changed is left in place, and the researcher can delete it from the Intel page.
        connection.execute(
            "DELETE FROM threat_cases WHERE case_code = 'PH-001' AND case_name = ? AND public_summary = ?",
            ("Mia Ash (placeholder)", PLACEHOLDER_SUMMARY),
        )
        _mark_done(connection, "remove_ph001_v1")

    if not _flag_set(connection, "seed_roadmap_v1"):
        for title, description, priority in STARTER_ROADMAP:
            connection.execute(
                "INSERT INTO research_tasks (title, description, status, priority, milestone) "
                "VALUES (?, ?, 'todo', ?, 'Starter roadmap')",
                (title, description, priority),
            )
        _mark_done(connection, "seed_roadmap_v1")
