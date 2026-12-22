---
id: 015
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 015 — `trigger/definition.py` goes

## scope

Remove the deprecated re-export; use `trigger/trigger.py`.

## prerequisites

- 011
- 266 (`pyproject.toml` no longer names `substrate.trigger.definition`; the commit hook runs `lint-imports`)

## artifact contract

### Files removed

- `src/substrate/trigger/definition.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/trigger/definition.py`

Remove `    definition.py` under `trigger/` in the FORM target tree.

### Content assertions

- `sh -c '! test -f src/substrate/trigger/definition.py'`
- `sh -c '! git grep -n trigger.definition -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] One module removed.