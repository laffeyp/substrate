---
id: 014
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 014 — `predicate/definition.py` goes

## scope

The deprecated re-export module is removed; importers use `predicate/predicate.py`.

## prerequisites

- 011
- 266 (`pyproject.toml` no longer names `substrate.predicate.definition`; the commit hook runs `lint-imports`)

## artifact contract

### Files removed

- `src/substrate/predicate/definition.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (target tree: delete `definition.py` under `predicate/`)

### Edits

`git rm src/substrate/predicate/definition.py`

In `FORM-substrate.md` target tree, remove line `    definition.py` from `predicate/`.

### Content assertions

- `sh -c '! test -f src/substrate/predicate/definition.py'`
- `sh -c '! git grep -n predicate.definition -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

Do not pytest `tests/topology/test_typed_topology.py` on this card: it still imports `Fragment` until cards 093–094.

## signal contract

### Emits

- none — behavior-preserving

## rules

- 11: delete unused code.

## self-review checklist

- [x] FORM in same commit.