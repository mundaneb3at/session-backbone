# Session Backbone

Work scattered across dozens of AI sessions turns into a black box, so these stdlib CLI tools verify export integrity, convert transcripts, and build a searchable thread ledger.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/backbone-dark.svg">
  <img width="480" src="docs/diagrams/backbone-light.svg" alt="A session export passes an integrity check and becomes converted records.">
</picture>

- **What:** Python 3 (stdlib) CLI tools to verify exports, convert transcripts, and query a cross-session thread ledger (`mundaneb3at/session-backbone`).
- **How:** `export-convert.py`, `census.py`, `threads-build.py`, and `threads-query.py` turn raw session exports into integrity-checked, searchable records.
- **Run:** `python3 -m unittest discover -s tests` (expects exit `0` on synthetic fixtures; never run on real personal exports).

Interactive 3D view: [mundaneb3at.github.io/showroom](https://mundaneb3at.github.io/showroom/)

## Pilot Architecture

- **Scope & boundary:** Offline stdlib pipeline over synthetic session fixtures; deterministic integrity checks and ledger builds separate audit records from model summaries.
- **Verification contract:** Exit-`0` unittest suite and reproducible file-tree census; see [Pilot Architecture](docs/PILOT-ARCHITECTURE.md).

## Deep Docs

- [Architecture & Flow](docs/ARCHITECTURE.md#session-backbone)
- [Usage & Quick-Check Matrix](docs/USAGE.md#session-backbone)
- [Verification & Provenance](docs/VERIFICATION.md#session-backbone)
- [Receipt-Checked Routing & Audit Playbooks](docs/PLAYBOOKS.md)
