# AGENTS.md

Notes for coding agents working in this repository. People should start with `README.md`.

## Checks

- Tests: `python -m unittest discover -s tests -p "test_*.py"`
- Script self-test: `python census.py --self-test`. The same flag works on `threads-build.py`, `threads-query.py`, `prompt-cluster.py`, `export-convert.py` and `map-history.py`.
- Patch whitespace: `git diff --check -- . ":(exclude)fixtures/_selftest"`

Self-tests rewrite files under `fixtures/_selftest/`. Run them in a scratch clone, or leave those changes out of your commit.

## Files

- `census.py` - file census with a completeness check.
- `threads-build.py`, `threads-query.py` - build and search the thread ledger.
- `prompt-cluster.py` - group similar prompts.
- `export-convert.py` - convert a chat export.
- `map-history.py` - map past sessions.
- `tests/`, `fixtures/` - regression tests and invented inputs.

## Rules

- Use only the inputs in `fixtures/`. Never commit a real chat export or session log.
- Some fixtures are pinned by hash. If a test reports a hash change, find the cause before updating the hash.
