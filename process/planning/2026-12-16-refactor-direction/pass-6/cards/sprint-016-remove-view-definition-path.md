---
id: 016
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 016 — `view/definition.py` goes

## scope

Remove the deprecated re-export; use `view/view.py`.

## prerequisites

- 011
- 266 (`pyproject.toml` no longer names `substrate.view.definition`; the commit hook runs `lint-imports`)

## artifact contract

### Files removed

- `src/substrate/view/definition.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/view/definition.py`

Remove `    definition.py` under `view/` in the FORM target tree.

### Content assertions

- `sh -c '! test -f src/substrate/view/definition.py'`
- `sh -c '! git grep -n view.definition -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] One module.