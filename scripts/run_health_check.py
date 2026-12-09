"""Print the Project S.I.R.E.N. health report to the terminal.

Usage:
    python scripts/run_health_check.py

Exit code is 0 when every required check passes, and 1 otherwise.
Optional tools never cause a failure.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from siren.config import load_config  # noqa: E402
from siren.services.health import run_all_checks  # noqa: E402


def main() -> int:
    config = load_config()
    checks = run_all_checks(config.db_path)
    width = max(len(check.name) for check in checks)
    failures = 0
    for check in checks:
        status = check.status_label.upper()
        if not check.passed and check.required:
            failures += 1
        print(f"[{status:>9}] {check.name.ljust(width)}  {check.detail}")
    print()
    print("All required checks passed." if failures == 0 else f"{failures} required check(s) need attention.")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
