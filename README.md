# Session Backbone

<!-- PRE-PUBLISH: the badge below is a local placeholder. After the first public CI run, swap it for the live badge:
[![CI](https://github.com/mundaneb3at/session-backbone/actions/workflows/ci.yml/badge.svg)](https://github.com/mundaneb3at/session-backbone/actions/workflows/ci.yml)
-->
![CI badge placeholder: pre-publish, no public CI run yet](docs/ci-badge-prepublish.svg)

Work scattered across dozens of AI sessions turns into a black box, so these stdlib CLI tools verify export integrity, convert transcripts, and build a searchable thread ledger.

![Session Backbone data flow: ingest, index and query, with fault injection and producer stamps guarding every stage](docs/dataflow.svg)

| Proof | Number | Check it yourself |
|---|---|---|
| Unit tests | **59 pass** | `python -m unittest discover -s tests` |
| Built-in self-test assertions | **156 pass** across 6 scripts | `python <script>.py --self-test` |
| Planted mutations | **52 of 52 rejected**, clean control passes | `python tests/mutation_matrix.py --fixtures tests/fixtures/capture_integrity` |
| Dependencies | Python 3 standard library | read the imports |

## Fresh-clone quickstart

```
git clone https://github.com/mundaneb3at/session-backbone.git
cd session-backbone
python -m unittest discover -s tests -p "test_*.py"
```

Ends with `Ran 59 tests` and `OK` (exit 0). Nothing to install. One script on its own: `python threads-query.py --self-test` ends with `SELF-TEST PASS: 10 assertions`. Fixtures are synthetic.

## Planted-fault demo: watch the checks fail

A check that cannot fail proves nothing. These commands plant faults in the synthetic fixtures and show the tools refusing them. They write only to `demo-out/`, which you can delete afterwards.

**1. A ledger built from partial history must not look complete.** Build the recurrence ledger with every input, then rebuild it with the pre-July inputs left out:

```
python map-history.py --catalog fixtures/map-history/catalog.jsonl --prompts fixtures/map-history/prompts.jsonl --quotes fixtures/map-history/quotes.jsonl --require-pre-july --now 2026-07-26 --out demo-out/MAP-HISTORY.md
python map-history.py --catalog fixtures/map-history/catalog.jsonl --require-pre-july --now 2026-07-26 --out demo-out/MAP-HISTORY.md
```

The first run exits 0 and the file header says `producer-status: ok`. The second prints `FAIL: pre-July lane loaded 0 records; ledger would be July-only` and exits 2. It does not write a July-only ledger: it keeps the old body and flips only the header line to `producer-status: FAILED (marked stale <time>)`, so the old file can no longer pass as current (`producer_stamp.py`).

**2. Every file needs a disposition.** Run the census with a dispositions file that misses one file:

```
python census.py --root fixtures/census-tree --exclude excluded-cache --dispositions fixtures/dispositions.csv --assert-complete --out demo-out/census
```

It prints `UNASSIGNED: 1` and `lonely.txt`, then exits 1. Swap in `fixtures/dispositions-complete.csv` and it prints `UNASSIGNED: 0` and exits 0.

**3. Break the data, not the checker.** The mutation matrix starts from a known-good capture packet, applies 52 single mutations (42 replayed controls plus 10 regressions found in review), and expects an independent oracle to reject each one. The oracle imports none of the pipeline code, so a bug shared by both cannot pass unseen:

```
python tests/mutation_matrix.py --fixtures tests/fixtures/capture_integrity
```

Prints `{"cases": 52, "control_result": "PASS", "failed": 0, "passed": 52, "result": "PASS", ...}`. The self-tests use the same idea: `python map-history.py --self-test` prints two `FAIL:` lines on purpose and still ends with `SELF-TEST PASS: 67 assertions`.

## What is in here

| File | What it does |
|---|---|
| `export-convert.py` | Converts claude.ai export conversations into Markdown |
| `census.py` | Full file-tree census; flags files with no disposition |
| `threads-build.py` / `threads-query.py` | Builds a work-state ledger that records where each claim came from, then queries it |
| `prompt-cluster.py` | Finds repeated, expensive instructions |
| `map-history.py` | Ledger of what keeps recurring across sessions |
| `producer_stamp.py` | Marks a generated file FAILED when its producer's re-run fails |
| `owner_events.py`, `schemas/` | Event normalization and record shapes |

## Why this exists

- A "done" written by one session is only a claim. The ledger shows `claimed-done@<source>`, so you know who said it.
- A ledger built from partial history looks complete. `map-history.py` exits `2` when the older records fail to load. Its self-test prints two `FAIL:` lines on purpose to show that.

Interactive 3D view: [mundaneb3at.github.io/showroom](https://mundaneb3at.github.io/showroom/)

## How this was built

Written with AI coding agents under my direction: I chose what to build, and nothing is published without my review. Don't take this README's word for a result: rerun the checks above, and see [Verification & Provenance](docs/VERIFICATION.md#session-backbone) for what is verified, what is pending and the known limits.

## Deep Docs

- [Architecture & Flow](docs/ARCHITECTURE.md#session-backbone)
- [Usage & Quick-Check Matrix](docs/USAGE.md#session-backbone)
- [Verification & Provenance](docs/VERIFICATION.md#session-backbone)
- [Receipt-Checked Routing & Audit Playbooks](docs/PLAYBOOKS.md)
- [Scope and verification boundary](docs/PILOT-ARCHITECTURE.md)
