"""Create or upgrade the local SIREN database. Safe to run repeatedly.

Usage (from the project folder, with the virtual environment active):
    python scripts/initialize_database.py
    python scripts/initialize_database.py --db /path/to/other.sqlite3

Existing research records are never deleted or overwritten.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Make the 'siren' package importable when this file is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from siren.config import load_config  # noqa: E402
from siren.database.initialize import initialize_database  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize the Project S.I.R.E.N. database.")
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Optional path to the SQLite file. Defaults to data/local/siren.sqlite3.",
    )
    args = parser.parse_args(argv)

    db_path = args.db.expanduser().resolve() if args.db else load_config().db_path
    summary = initialize_database(db_path)
    print(f"Database ready at: {db_path}")
    print(
        f"Schema version: {summary['schema_version']} "
        f"(migrations applied this run: {summary['migrations_applied']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
