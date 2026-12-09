# Threat model: Project S.I.R.E.N.

Status: **Phase 1 draft.** Updated when each module is added. The scope is the single-user, local MVP.
This is not a production security certification.

## 1. Scope and assumptions

- One researcher, one computer, one local database.
- The app is started by that researcher and bound to `localhost`.
- The computer's operating system account is trusted. If an attacker controls that account, the
  database can be read directly.
- The browser on the same computer is trusted to display the app.

## 2. Protected assets

| Asset | Why it matters | Sensitivity |
|---|---|---|
| Empirical participant data (Phase 3+) | Privacy and consent obligations | **High** |
| Private research notes and unpublished hypotheses | Intellectual property, research integrity | Medium–High |
| Uploaded evidence files (Phase 4) | May contain personal metadata (device, time, sometimes location) | High |
| Local database file | Contains all of the above | High |
| Backups and exports | Copies of the above | High |
| Research credibility | False claims or invented citations would harm the field | High |
| Individuals named in threat cases | Documented harm to real people | High |

## 3. Trust boundaries

```
  Researcher  ──►  Browser (same machine)  ──►  Streamlit server (localhost:8501)  ──►  SQLite file
                                                  │                                       │
                                                  └──►  Local files (uploads, exports)   │
  ✖ Network / internet  (no boundary crossed by design)                                    │
  ✖ Third-party services, telemetry, AI APIs (none used)                                   │
```

Crossing into the network would be a new trust boundary and requires a new review.

## 4. Data flows

| Flow | Data | Protection |
|---|---|---|
| Researcher to app | Form input, selections | Validation (`siren/validation/`); parameterized SQL |
| App to database | Records, settings | Foreign keys, CHECK constraints, transactions |
| Database to app | Records for display | Read-only queries in services |
| App to export file | Reports, CSV, JSON (Phase 5) | Sanitized CSV cells, safe file names, path containment, no local paths by default |
| File to app (Phase 4) | Uploaded images and text | Size and type limits, no execution, no network, hashing only |
| App to network | **None** | No outbound code exists |

## 5. Threats and mitigations

| # | Threat | Likelihood / impact | Mitigation in place | Planned mitigation |
|---|---|---|---|---|
| T1 | Accidental publication of participant data (copied to a public repo or shared) | Medium / High | `data/local/`, `exports/`, `backups/`, `uploads/` in `.gitignore`; separate data classes | Export filters that refuse empirical rows (Phase 3); small-group suppression |
| T2 | Invented or unverified citations presented as real | Medium / High | Verification status defaults; no bulk import of references | Verified reference seed only; "requires verification" label on exports |
| T3 | Proposed concepts presented as established theory | Medium / Medium | Project labels; theory status field | Labels in every report section |
| T4 | Software mistaken for ethics approval | Medium / High | Integrity notice on every page; ETHICS.md | Ethics checklist gate that requires an external approval entry |
| T5 | Network exposure of the server | Low / High | Bound to localhost; telemetry off in config | Documented warning; no reverse proxy support |
| T6 | SQL injection | Low / High | Parameterized queries throughout | Code review rule in CLAUDE.md; tests |
| T7 | Path traversal in file names or uploads | Low / High | `safe_filename`, `ensure_within` (tested incl. symlinks) | Apply to every upload and export path |
| T8 | CSV formula injection in exports | Medium / Medium | `sanitize_csv_cell` (tested) | Apply to every CSV writer |
| T9 | Malicious file upload (executable, zip bomb, huge file) | Medium / High (Phase 4) | Not yet implemented | Type allowlist, size limit (25 MB default), never executed, no temp execution |
| T10 | Metadata reveals location or identity of a person in an uploaded image | High / High (Phase 4) | Not yet implemented | Location hidden by default; warning when GPS is present |
| T11 | Misuse for targeting or profiling real people | Low / High | Scope rules; no features for it; ETHICS.md | Review of every feature against the brief before merge |
| T12 | Corrupted database after crash | Low / Medium | WAL mode; transactions; integrity check in health report | Backup command in user guide; backup/restore module (Phase 5) |
| T13 | Dependency supply-chain compromise | Low / High | Version ranges in requirements; CI on GitHub | Pin with a lock file before release; review updates |
| T14 | Leakage through logs | Low / Medium | No logging of record contents; no logging module used yet | Privacy-conscious logging rules before Phase 3 |
| T15 | Accidental deletion of research records | Medium / High | Initialization never drops tables; destructive actions planned to need confirmation | Confirmation dialogs and backups (Phase 5) |
| T16 | Showing the local database path in shared screenshots or exports | Medium / Low | Path shown only in Settings; export setting off by default | Redaction option in reports |

## 6. Privacy risks

- **Re-identification** from small groups in statistics. Mitigation planned: small-group suppression (Phase 3).
- **Sensitive inference** from aggregate data. The app will not infer sensitive characteristics about people.
- **Over-collection.** The schema has no fields for names, contact details, locations, or credentials.
  The Settings researcher name is optional and stored locally.
- **Personal evidence.** Image metadata may include device identifiers and times. Phase 4 will show metadata
  availability and hide location by default.

## 7. Residual risks (accepted for the MVP)

1. Anyone with access to the computer's user account can read the database. Use full-disk encryption
   (FileVault, BitLocker, LUKS) to reduce this.
2. No authentication. Acceptable only because the app is single-user and localhost-only.
3. The Streamlit framework and its dependencies receive updates that this project must track.
4. Human error in choosing which data to import or publish. Mitigated by labels, not eliminated.
5. Backups are plain copies and are not encrypted by the application.

## 8. Deployment limitations

- **Not a multiuser platform.** Do not run it on a shared server. No user accounts, roles, or audit trail.
- **Not for internet deployment.** Exposing the port would require authentication, TLS, rate limiting,
  and a new threat model.
- **Not for handling identifiable participant data** until ethics approval, consent records, and the
  Phase 3 separation controls are in place and tested.

## 9. Review schedule

Review this model at the end of each phase and before any release. Record changes in `CHANGELOG.md`.
