# Session Backbone

Work scattered across dozens of AI sessions turns into a black box, so these stdlib CLI tools verify export integrity, convert transcripts, and build a searchable thread ledger.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/backbone-dark.svg">
  <img width="480" src="docs/diagrams/backbone-light.svg" alt="A session export passes an integrity check and becomes converted records.">
</picture>

| Proof | Number | Check it yourself |
|---|---|---|
| Unit tests | **14 pass** | `python -m unittest discover -s tests` |
| Built-in self-test assertions | **156 pass** across 6 scripts | `python <script>.py --self-test` |
| Dependencies | Python 3 standard library | read the imports |

## Run one check

```
python threads-query.py --self-test
```

Ends with `SELF-TEST PASS: 10 assertions`. Fixtures are synthetic.

## What is in here

| File | What it does |
|---|---|
| `export-convert.py` | Converts claude.ai export conversations into Markdown |
| `census.py` | Full file-tree census; flags files with no disposition |
| `threads-build.py` / `threads-query.py` | Builds a work-state ledger that records where each claim came from, then queries it |
| `prompt-cluster.py` | Finds repeated, expensive instructions |
| `map-history.py` | Ledger of what keeps recurring across sessions |
| `owner_events.py`, `schemas/` | Event normalization and record shapes |

## Why this exists

- A "done" written by one session is only a claim. The ledger shows `claimed-done@<source>`, so you know who said it.
- A ledger built from partial history looks complete. `map-history.py` exits `2` when the older records fail to load. Its self-test prints two `FAIL:` lines on purpose to show that.

Interactive 3D view: [mundaneb3at.github.io/showroom](https://mundaneb3at.github.io/showroom/)

## Deep Docs

- [Architecture & Flow](docs/ARCHITECTURE.md#session-backbone)
- [Usage & Quick-Check Matrix](docs/USAGE.md#session-backbone)
- [Verification & Provenance](docs/VERIFICATION.md#session-backbone)
- [Receipt-Checked Routing & Audit Playbooks](docs/PLAYBOOKS.md)
- [Scope and verification boundary](docs/PILOT-ARCHITECTURE.md)
