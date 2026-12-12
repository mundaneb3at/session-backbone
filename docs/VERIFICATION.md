# Verification & Provenance Ledger

This document preserves the verification status, limits, and provenance notes moved off the main pin READMEs. All six pins were authored with AI coding agents under owner direction and are staged for owner review before release cutover.

---

## `ai-courier`

- **Smoke check:** no unit suite is shipped. The repo is PowerShell, so `python3 -m unittest discover -s tests` exits `1` (no `tests` folder; 2026-12-07 staging run). The self-checks are the canaries `peer-side\canary.ps1` and `host-side\canary.ps1`, with expected results in `peer-side\canary\EXPECTED.md`; they change local Windows state, so they were not executed for this ledger.
- **Recorded local run:** Quarantined note reader passed 26 of 26 tests on scratch copies and refused 5 of 5 attack cases in an earlier agent-run local verification (logs in `docs/test-evidence/`; the test scripts are not shipped).
- **Pending before release:** Install parity check for the release path.
- **Limits:** No unit suite is shipped; the evidence is the recorded canary and support-loop logs in `docs/test-evidence/`, a point-in-time snapshot. It does not establish a general pass rate.
- **Licence:** MIT (see `LICENSE`).

## `codex-token-tracker`

- **Smoke check:** `npm test` (Node, no packages) — expects exit code `0`, 25 tests: 9 in `tests/tracker.test.js` (session labels, weekly reset estimate, missing reset, 7-day primary window treated as weekly, one-decimal compact quota, report headers, CLI subprocess with `--data-dir`, `CODEX_SESSIONS_DIR` override, `--serve` `/api` JSON) and 16 in `tests/edge-cases.test.js` (empty or malformed input, CRLF, non-numeric and huge values, unicode paths, duplicate events and sessions, date boundaries, quota clamping). 2026-12-11 stage run: 9/9 and 16/16 pass.
- **Fixture report:** `node codex-token-tracker.js --all --data-dir=tests/fixtures/codex-home` exits `0` (2026-12-11 stage run).
- **Pending before release:** Compare the fixture report against a text equivalent.
- **Limits:** The tests use synthetic fixtures with invented counts and labels; claims are limited to a plain-text terminal report and local dashboard over logged metadata.
- **Licence:** MIT (see `LICENSE`).

## `brain-index`

- **Smoke check:** `python3 brain-index/test-classify-rules.py` and `python3 brain-index/test-or-fallback.py` — each exits `0` and prints `PASS`. The full 10-step CI sequence (`.github/workflows/ci.yml`: synthetic fixtures, `brain.py build --full`, coverage gate against a broken copy, 3-query search smoke) exited `0` at every step on a 2026-12-11 stage copy (index: 70 files, 163 chunks; smoke: 3 queries, 0 failures).
- **Pending before release:** Record a local text search receipt on the release candidate.
- **Limits:** The CI notes are generated placeholders, not the full release index. Claim is limited to local full-text search (SQLite FTS5).
- **Licence:** MIT (see `LICENSE`).

## `coach-cue-engine`

- **Smoke check:** `python3 -m unittest discover -s tests` — expects exit code `0`, 27 tests (freshness window, fail-closed plan checks, durable claims, restart skip, timeout marked ambiguous). 2026-12-11 stage run: `Ran 27 tests`, `OK`.
- **Recorded local run:** A pytest rerun on a repository clone recorded 27 tests passed.
- **Pending before release:** Capture a duplicate-delivery receipt from the release candidate.
- **Limits:** The tests use invented cues, temporary state files and a stand-in for the Discord webhook, so no real message is sent. They simulate a restart and a timeout; a live scheduled task and real webhook delivery need separate checks.
- **Licence:** MIT (see `LICENSE`).

## `ai-starter-kit`

- **Smoke check:** On a disposable Windows account, `powershell -NoProfile -File ./setup.ps1 -Tool none -Base ./smoke-base` — expects exit code `0`; edit one created file, re-run, and confirm the edit is preserved.
- **Recorded local run:** 21 reusable skills and 3 tool configs; setup passed a fresh Windows 11 account test; an external adaptation review produced 27 findings, of which 17 were confirmed and fixed.
- **2026-12-11 stage run:** `setup.ps1 -Tool none -Base <scratch folder>` exited `0` and created 42 files; a re-run kept a hand edit (exit `0`). Same account, not a disposable one.
- **Pending before release:** Re-run the Quick Check on a disposable account; owner to decide whether the three Setup Lite playbooks ([PLAYBOOKS.md](PLAYBOOKS.md)) ship in this repo.
- **Licence:** MIT (see `LICENSE`).

## `session-backbone`

- **Smoke check:** `python3 -m unittest discover -s tests` — expects exit code `0`, 14 tests. 2026-12-11 stage run: `Ran 14 tests in 12.911s`, `OK`; the six `--self-test` modes pass 156 assertions.
- **Recorded local run:** On 2026-09-17, the suite ran 14 tests in 14.118 s on a fresh scratch clone and exited `0`. A 2026-09-04 census recorded 68 files, ~24 test and fixture paths, 14 unittest definitions, and 1 green CI workflow.
- **Pending before release:** Rerun the full suite on the release candidate.
- **Limits:** Census counts are dated and may have changed. Always test with invented fixtures, never real session exports.
- **Licence:** MIT (see `LICENSE`).
