"""Development milestones shown on the Command Center.

Status values describe the codebase, not intentions:
* ``complete``     - implemented and covered by automated tests
* ``in_progress``  - partly implemented
* ``planned``      - not started

Update this table in the same change that completes a phase, and keep
DEVELOPMENT_PLAN.md and CHANGELOG.md in step with it.
"""

from __future__ import annotations

ROADMAP: tuple[tuple[str, str, str], ...] = (
    ("Phase 1", "Foundation: structure, database, shared interface, branding, Command Center", "in_progress"),
    ("Phase 2", "Research MVP: Mind, Intel, Research Journal, CRUD, import/export", "in_progress"),
    ("Phase 3", "Behavioral research and analytics: Lab, synthetic data, statistics, notebooks", "planned"),
    ("Phase 4", "Technical evidence laboratory: SIREN Identity, hashing, metadata", "planned"),
    ("Phase 5", "Defense and reporting: Shield, Reports, backups, documentation", "planned"),
    ("Phase 6", "Release preparation: security and ethics review, clean install test", "planned"),
)

STATUS_LABELS: dict[str, str] = {
    "complete": "Complete",
    "in_progress": "In progress",
    "planned": "Planned",
}
