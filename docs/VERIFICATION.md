# Verification & Provenance Ledger

This document preserves the verification status, limits, and provenance notes moved off the main pin READMEs. All six pins were authored with AI coding agents under owner direction and are staged for owner review before release cutover.

---

## `ai-courier`

- **Smoke check:** `powershell -NoProfile -File lib\messenger-lib.ps1 -SelfTest` (library self-test) and `powershell -NoProfile -File tests\run-tests.ps1` (unit suite: it parses the scripts and loads their functions without running the script bodies, and removes only the temp folder it created). 2026-12-12 stage run on Windows PowerShell 5.1: `SELFTEST: 38 passed, 0 failed` and `TESTS: 26 passed, 0 failed`. The canaries `peer-side\canary.ps1` and `host-side\canary.ps1`, with expected results in `peer-side\canary\EXPECTED.md`, change local Windows state, so they were not executed for this ledger.
- **Recorded local run:** Quarantined note reader passed 26 of 26 tests on scratch copies and refused 5 of 5 attack cases in an earlier agent-run local verification (logs in `docs/test-evidence/`; the test scripts are not shipped).
- **Pending before release:** Install parity check for the release path.
- **Limits:** The self-test and the unit suite were run on Windows PowerShell 5.1 only. The canary and support-loop evidence is the recorded logs in `docs/test-evidence/`, a point-in-time snapshot. It does not establish a general pass rate.
- **Licence:** MIT (see `LICENSE`).

## `codex-token-tracker`

- **Smoke check:** `npm test` (Node, no packages) — expects exit code `0`, 36 tests: 9 in `tests/tracker.test.js` (session labels, weekly reset estimate, missing reset, 7-day primary window treated as weekly, one-decimal compact quota, report headers, CLI subprocess with `--data-dir`, `CODEX_SESSIONS_DIR` override, `--serve` `/api` JSON), 16 in `tests/edge-cases.test.js` (empty or malformed input, CRLF, non-numeric and huge values, unicode paths, duplicate events and sessions, date boundaries, quota clamping) and 6 in `tests/codex-with-quota.test.js` (the `quota:codex` wrapper: `--help`, `--once` on fixture and on empty data, launch with pass-through arguments and the child's exit code, `--interval` clamping, a terminal-title escape with no control characters inside) and 5 in `tests/dry-run.test.js` (`--dry-run` exits `0` and leaves a snapshot of the data dir, cwd and home byte-identical; same text on every run and the same digest in `--json`; a missing data dir exits `2` and creates nothing; `--dry-run` beats `--serve` and `--quota --watch`; a negative control proving the snapshot check catches a planted write). 2026-12-12 stage run (Node v24.15.0, Windows): 9/9, 16/16, 6/6 and 5/5 pass; the 5 dry-run tests run against the pre-change `src/tracker.js` give 1 pass / 4 fail (the pass is the negative control, which never calls the tracker).
- **Fixture report:** `node codex-token-tracker.js --all --data-dir=tests/fixtures/codex-home` exits `0` (2026-12-12 stage run).
- **Fixed 2026-12-12:** on Windows, `npm run quota:codex` crashed with `spawn EINVAL` before Codex started, because current Node releases (since 18.20.2 and 20.12.2) refuse to spawn a `.cmd` shim without a shell. `src/codex-with-quota.js` now starts the shim through the shell with quoted arguments and reports a failed launch instead of crashing; the wrapper tests went from 3 of 6 passing to 6 of 6.
- **Pending before release:** Compare the fixture report against a text equivalent.
- **Limits:** The tests use synthetic fixtures with invented counts and labels; claims are limited to a plain-text terminal report and local dashboard over logged metadata.
- **Licence:** MIT (see `LICENSE`).

## `brain-index`

- **Smoke check:** `python3 brain-index/test-classify-rules.py` and `python3 brain-index/test-or-fallback.py` — each exits `0` and prints `PASS`. The full CI sequence (`.github/workflows/ci.yml`, 10 run steps holding 12 commands: synthetic fixtures, `brain.py build --full`, the unit files `test_brain_units.py` and `test_brain_fs_units.py`, coverage gate against a broken copy, 3-query search smoke) exited `0` at every command on a 2026-12-12 stage copy (index: 70 files, 164 chunks; unit files: 12 and 8 cases, `OK`; smoke: 3 queries, 0 failures).
- **Pending before release:** Record a local text search receipt on the release candidate.
- **Limits:** The CI notes are generated placeholders, not the full release index. Claim is limited to local full-text search (SQLite FTS5).
- **Licence:** MIT (see `LICENSE`).

## `coach-cue-engine`

- **Smoke check:** `python3 -m unittest discover -s tests` — expects exit code `0`, 44 tests (freshness window, fail-closed plan checks, durable claims, restart skip, timeout marked ambiguous, cue text formatting, the `sim/make-sim-plan.py` plan generator). 2026-12-12 stage run: `Ran 44 tests`, `OK`.
- **Recorded local run:** A pytest rerun on a repository clone passed 27 of 27, before the cue-formatting and plan-generator test files were added.
- **Pending before release:** Capture a duplicate-delivery receipt from the release candidate.
- **Limits:** The tests use invented cues, temporary state files and a stand-in for the Discord webhook, so no real message is sent. They simulate a restart and a timeout; a live scheduled task and real webhook delivery need separate checks.
- **Licence:** MIT (see `LICENSE`).

## `ai-starter-kit`

- **Smoke check:** On a disposable Windows account, `powershell -NoProfile -File ./setup.ps1 -Tool none -Base ./smoke-base` — expects exit code `0`; edit one created file, re-run, and confirm the edit is preserved.
- **Recorded local run:** 21 reusable skills and 3 tool configs; setup passed a fresh Windows 11 account test; an external adaptation review produced 27 findings, of which 17 were confirmed and fixed.
- **2026-12-12 stage run:** `setup.ps1 -Tool none -Base <scratch folder>` exited `0` and created 43 files (11 in `work\`, 10 templates, 21 skills and the skills README; the 2026-12-11 record said 42 for the same file set); a re-run kept a hand edit (exit `0`). Same account, not a disposable one.
- **Hook tests:** `powershell -NoProfile -File tests\hooks.tests.ps1` feeds the Claude Code hooks `tools\claude-code\hooks\ps51-command-gate.ps1` and `rules-reshow.ps1` JSON on stdin with TEMP redirected. 2026-12-12 stage run: `TESTS: 16 passed, 0 failed`.
- **Pending before release:** Re-run the Quick Check on a disposable account; owner to decide whether the three Setup Lite playbooks ([PLAYBOOKS.md](https://github.com/mundaneb3at/ai-starter-kit/blob/master/docs/PLAYBOOKS.md)) ship in this repo.
- **Licence:** MIT (see `LICENSE`).

## `session-backbone`

- **Smoke check:** `python3 -m unittest discover -s tests` — expects exit code `0`, 59 tests (about 20 s). 2026-12-12 stage run: `Ran 59 tests in 18.869s`, `OK`; the six `--self-test` modes pass 156 assertions (`map-history.py` prints two `FAIL:` lines on purpose and still exits `0`).
- **Recorded local run:** On 2026-09-17, the suite ran 14 tests in 14.118 s on a fresh scratch clone and exited `0`. A 2026-09-04 census recorded 68 files, ~24 test and fixture paths, 14 unittest definitions, and 1 green CI workflow.
- **Pending before release:** Rerun the full suite on the release candidate.
- **Limits:** Census counts are dated and may have changed. Always test with invented fixtures, never real session exports.
- **Licence:** MIT (see `LICENSE`).
