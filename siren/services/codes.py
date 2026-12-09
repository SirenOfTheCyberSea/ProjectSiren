"""Generate human-readable record codes such as THY-001 or INTEL-004.

Codes are only for people to read and cite. The database id remains the real key.
"""

from __future__ import annotations

import sqlite3

# Only these table and column names may be used. Table names are never taken from user input.
_ALLOWED: frozenset[tuple[str, str]] = frozenset(
    {
        ("psychological_theories", "theory_code"),
        ("threat_cases", "case_code"),
        ("research_publications", "publication_code"),
    }
)


def next_code(connection: sqlite3.Connection, table: str, column: str, prefix: str, width: int = 3) -> str:
    """Return the next free code for ``table.column``, for example ``THY-007``.

    Based on the row count, not the database id, so gaps left by deletions never create jumps.
    """
    if (table, column) not in _ALLOWED:
        raise ValueError(f"Code generation is not allowed for {table}.{column}")
    number = int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    while True:
        number += 1
        code = f"{prefix}-{number:0{width}d}"
        taken = connection.execute(f"SELECT 1 FROM {table} WHERE {column} = ?", (code,)).fetchone()
        if taken is None:
            return code
