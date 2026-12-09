# Security policy

## Supported deployment

Project S.I.R.E.N. is designed as a **single-user, local application**. It binds to `localhost` by
default (`.streamlit/config.toml`) and has **no authentication**. Do not expose it to a network,
the internet, or shared machines. Do not place it behind a reverse proxy without adding
authentication and reviewing the threat model in `docs/threat_model.md`.

## Security features implemented in Phase 1

- Parameterized SQL queries everywhere (`?` placeholders).
- Foreign key enforcement and SQLite integrity checks in the health report.
- Input validation for codes, years, numbers, DOIs, URLs (http/https only), and tags.
- Path containment helper (`ensure_within`) that blocks traversal and symlink escapes.
- Safe file name helper (`safe_filename`).
- CSV formula-injection protection (`sanitize_csv_cell`).
- SHA-256 and SHA-512 helpers (tested against published vectors).
- No telemetry, no external network calls, usage statistics disabled in Streamlit.

## Not yet implemented (see docs/threat_model.md)

File upload handling (Phase 4), HTML sanitization for exports (Phase 5), backups with confirmation (Phase 5).

## Reporting a vulnerability

Please report security issues privately to the project author rather than opening a public issue.
Include the affected version, steps to reproduce, and the expected impact. Do not include real
participant data, private research notes, or credentials in a report.

Contact details will be added before the first public release.

## Handling private data

- Keep `data/local/`, `exports/`, `backups/`, and `uploads/` out of Git (already in `.gitignore`).
- Do not paste database contents or participant responses into issues, chats, or screenshots.
- Use the synthetic data generator (Phase 3) for demonstrations.
