"""SQLite connection handling.

Every connection:
* enforces foreign keys (SQLite leaves them OFF by default),
* returns rows that can be accessed by column name,
* uses a transaction that commits on success and rolls back on error.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


def connect(db_path: Path | str) -> sqlite3.Connection:
    """Open a connection to the SQLite file, creating its folder if needed."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


@contextmanager
def transaction(db_path: Path | str) -> Iterator[sqlite3.Connection]:
    """Yield a connection inside a transaction and always close it.

    Commits when the block finishes normally; rolls back and re-raises on error.
    """
    connection = connect(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
