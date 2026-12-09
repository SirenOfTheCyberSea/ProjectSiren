# Privacy information

Project S.I.R.E.N. is designed so that your research data stays on your computer.

## What the application does with data

- Stores records in a local SQLite file (`data/local/siren.sqlite3` by default).
- Stores your preferences in the same file.
- Writes exports and backups only where you ask, inside the project folder.
- Makes **no network connections** and sends **no telemetry**. Streamlit's usage statistics are turned off in
  `.streamlit/config.toml`.
- Listens on `localhost` only, so other computers on your network cannot reach it.

## What the application does not collect

- Passwords, credentials, or API keys.
- Private messages or conversation content.
- Precise locations.
- Real dating or social media profiles.
- Identifiers of research participants (the starter data contains none).

## Your responsibilities

- Keep `data/local/` and any `backups/` or `exports/` folders private.
- Do not commit them to Git or upload them to a public service.
- Check exports before sharing them. Exports will not include your local file paths unless you turn that option on.
- For research with people, follow your institution's ethics process before collecting any data.

See [ETHICS.md](../ETHICS.md) and [threat_model.md](threat_model.md).
