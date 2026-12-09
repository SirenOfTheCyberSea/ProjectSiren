# Research ethics statement: Project S.I.R.E.N.

## 1. What this software is

Project S.I.R.E.N. is a research platform for organizing literature, documenting public threat cases,
planning studies, analyzing data, inspecting evidence files, and writing defensive guidance.
It is **not**:

- a clinical, diagnostic, or validated psychological assessment instrument,
- an ethics review board, and it **does not provide ethics approval** for any study,
- a social engineering, seduction, or persuasion tool,
- a system for profiling, scoring, or ranking individuals or demographic groups,
- a monitoring system for relationships or individuals.

## 2. Commitments built into the software

| Commitment | How it is enforced |
|---|---|
| No recruitment, contact, or deception of participants | No recruitment or messaging features exist. Protocol tools are documentation only. |
| No ethics approval is claimed | Integrity notice on every page; ethics status is entered by the researcher with the correct external body. |
| Proposed concepts are not presented as established | Projects are labeled "Proposed"; theories carry a status field. |
| Citations are not verified automatically | `verification_status` defaults to `requires_verification`. |
| Synthetic and empirical data are separate | Separate data classes in `dataset_registry`; demo mode labels; empirical import requires confirmation (Phase 3). |
| Minimal personal data | No names, addresses, or identifiers are requested in the starter data. The Settings name field is optional and stored only locally. |
| No credentials, private messages, locations, or real dating profiles | Not collected by design. Schema has no fields for them. |
| No individual manipulation predictions | No such models exist. Analytics will refuse per-person susceptibility outputs by design (Phase 3). |
| No external transmission | No network code. The Streamlit server listens on localhost only. No telemetry. |
| Uploaded evidence is not executed or sent anywhere | Phase 4 design rule; see `docs/threat_model.md`. |

## 3. Responsibilities of the researcher

If you use this software for research involving people, you are responsible for:

1. obtaining review from an **independent ethics body** (for example, an IRB or REB) **before** recruiting,
2. obtaining informed consent that meets your jurisdiction's rules,
3. minimizing data and keeping participant data out of the demonstration database,
4. storing participant data in an access-controlled location, outside any public repository,
5. checking that statistics and claims match the evidence, and stating limitations,
6. not using findings to target, deceive, or pressure real people.

## 4. Responsibilities for the defensive use of the findings

Findings are intended to help people protect themselves and organizations. The framework
(S.I.R.E.N. Source, Influence, Risk, Emotional boundaries, Neutral validation) is a **proposed**
defensive framework. It must be evaluated before anyone relies on it. The platform must not be
used to design persuasion aimed at real people.

## 5. Language about victims

Documented cases involve real people who were harmed. Case records must describe documented facts,
avoid speculation about individuals, avoid victim-blaming language, and avoid details that could
identify private persons. Records about a victim should be reviewed by the researcher for privacy
before export.

## 6. Limits of this statement

This statement describes intent and built-in controls. It is not legal advice and does not replace
institutional review. Report any concern through the issue template "Research integrity or ethics concern".
