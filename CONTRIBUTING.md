# Contributing to Project S.I.R.E.N.

Thank you for helping. This is a research project, so accuracy and ethics matter as much as code.

## Before you start

1. Read [ETHICS.md](ETHICS.md) and [CLAUDE.md](CLAUDE.md). The rules there are not optional.
2. Set up the environment: [docs/installation.md](docs/installation.md).
3. Look at [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) and pick the first unchecked item in the current phase.

## What we accept

- Bug fixes with a test that fails before the fix and passes after.
- Features that are inside the approved scope in the project brief.
- Documentation corrections, especially clearer beginner instructions.
- Verified bibliographic details for foundational references (include the DOI and source).

## What we will not accept

- Features that profile, score, or rank individuals or groups by susceptibility or exploitability.
- Automated recruitment, messaging, or deceptive interaction tools.
- Credential, password, private message, precise location, or dating-profile collection.
- Facial recognition, reverse searches against real people, or scraping of social or dating sites.
- Invented citations, statistics, or incident details, even as placeholders presented as data.
- Telemetry or any external network calls from the application.

## Workflow

```bash
# create a branch
git checkout -b feature/short-description

# make the change, then check it
ruff format .
ruff check .
python -m pytest -q
```

- Keep changes small and focused. One concern per pull request.
- Update `CHANGELOG.md` under "Unreleased" and tick the matching item in `DEVELOPMENT_PLAN.md`.
- Describe what you tested and what you did **not** test.
- Do not include any data files from `data/local/`.

## Code style

- Business logic goes in `siren/services/` (or a new `siren/<area>/` package). UI code goes in
  `views/` and `siren/components/`.
- Put every SQL statement in `siren/database/` or `siren/services/`, and always use parameters.
- Add type hints and short docstrings that explain *why*, not only *what*.

## Licensing

The project does not yet have a license. Contributions will require the contributor's agreement
once a license is chosen, so please wait for that before submitting substantial code.
