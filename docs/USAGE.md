# Usage & Quick-Check Matrix (Pins 1, 3, 4, 6)

Run each command from the repository root. `brain-index`, `coach-cue-engine` and `session-backbone` use the Python 3 standard library only (no external packages); `ai-courier` is PowerShell (Windows). The other two pins document their checks in their own repos: `codex-token-tracker` runs `npm test` (Node, no packages) and `ai-starter-kit` has a `setup.ps1` smoke run and hook tests (see [VERIFICATION.md](VERIFICATION.md)).

## `ai-courier`

ai-courier is PowerShell, not Python.

```powershell
powershell -NoProfile -File lib\messenger-lib.ps1 -SelfTest
powershell -NoProfile -File tests\run-tests.ps1
powershell -NoProfile -File peer-side\canary.ps1
```

- **Expected:** the self-test ends `SELFTEST: 38 passed, 0 failed` and the unit suite ends `TESTS: 26 passed, 0 failed`. The canary gives the results described in `peer-side\canary\EXPECTED.md` (a hostile test drop and a clean one) and changes local Windows state. The host-side twin is `host-side\canary.ps1`.
- **Install check:** `powershell -NoProfile -File peer-side\doctor.ps1` (see `peer-side/INSTALL.md`).
- **Checks:** `peer-side\update.ps1` verifies the release signature with `ssh-keygen -Y verify`, compares every file's SHA-256 with the signed manifest, and refuses modified or undeclared files.

## `brain-index`

```sh
python3 brain-index/test-classify-rules.py
python3 brain-index/test-or-fallback.py
```

- **Expected:** both exit `0` and print `PASS`.
- **Full check:** the 10 run steps (12 commands) in `.github/workflows/ci.yml` build a synthetic index (`python3 brain-index/brain.py build --full`), run the unit files `test_brain_units.py` and `test_brain_fs_units.py`, run the coverage gate against a deliberately broken copy, and run a 3-query search smoke (`smoke-find.py`). `test-coverage-gate.py` and `smoke-find.py` need that built index; without it they exit `1`.
- **Search:** a local SQLite FTS5 full-text index; an OR fallback still returns rows when no single note matches every word.

## `coach-cue-engine`

```sh
python3 -m unittest discover -s tests
```

- **Expected:** exit `0`, 44 tests.
- **Checks:** the freshness window, midnight and DST handling; duplicate cue IDs and wrong-date plans fail closed; a claim is durable and a second claim loses; a sent cue is skipped after a restart; a timeout is marked ambiguous and never retried. The tests use a stand-in for the Discord webhook, so no real message is sent.

## `session-backbone`

```sh
python3 -m unittest discover -s tests
```

- **Expected:** exit `0`, 59 tests (about 20 s).
- **Core CLI entry points:**
  - `export-convert.py` — verify and convert a fixture export.
  - `census.py` — emit a repository file-tree census.
  - `threads-build.py` — build the thread ledger from converted exports.
  - `threads-query.py` — search the built thread ledger.
- **Safety rule:** Always run against synthetic fixtures, never real personal session exports.
