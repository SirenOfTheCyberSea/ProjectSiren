"""Repeatable database initialization.

``initialize_database`` is safe to run many times:
* it only creates tables and indexes that do not exist (``IF NOT EXISTS``),
* it applies each migration once, recording it in ``schema_versions``,
* it seeds starter rows only when they are missing, so researcher edits are never overwritten.
"""

from __future__ import annotations

from pathlib import Path

from siren.database.connection import connect, transaction
from siren.database.schema import MIGRATIONS, SCHEMA_VERSION, SCHEMA_VERSIONS_TABLE
from siren.database.seed import seed_defaults


def initialize_database(db_path: Path | str) -> dict[str, int]:
    """Create or upgrade the database at ``db_path``.

    Returns a small summary: the schema version now installed and the number of
    migrations applied during this call.
    """
    applied_now = 0
    with transaction(db_path) as connection:
        connection.execute(SCHEMA_VERSIONS_TABLE)
        installed = {
            row["version"] for row in connection.execute("SELECT version FROM schema_versions").fetchall()
        }
        for version, description, statements in MIGRATIONS:
            if version in installed:
                continue
            for statement in statements:
                connection.execute(statement)
            connection.execute(
                "INSERT INTO schema_versions (version, description) VALUES (?, ?)",
                (version, description),
            )
            applied_now += 1
        seed_defaults(connection)

    return {"schema_version": SCHEMA_VERSION, "migrations_applied": applied_now}


def get_schema_version(db_path: Path | str) -> int:
    """Return the highest installed schema version, or 0 if the database is empty."""
    if not Path(db_path).exists():
        return 0
    connection = connect(db_path)
    try:
        row = connection.execute("SELECT MAX(version) AS v FROM schema_versions").fetchone()
        return int(row["v"] or 0)
    except Exception:
        # Table missing: the file exists but is not an initialized SIREN database.
        return 0
    finally:
        connection.close()
