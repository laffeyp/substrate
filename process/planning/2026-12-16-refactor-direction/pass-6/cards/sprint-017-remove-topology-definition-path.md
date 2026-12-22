---
id: 017
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 017 — `topology/definition.py` goes

## scope

Remove the deprecated re-export of `Topology`; use `topology/topology.py`.

## prerequisites

- 011

## artifact contract

### Files removed

- `src/substrate/topology/definition.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/topology/definition.py`

Remove `    definition.py` under `topology/` in the FORM target tree.

### Content assertions

- `sh -c '! test -f src/substrate/topology/definition.py'`
- `sh -c '! git grep -n topology.definition -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/topology/test_composition.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] One module.