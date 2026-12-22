---
id: 024
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 024 — `topology/builder.py` goes

## scope

Remove `TopologyBuilder`; topologies are named classes with `__init__` (comment 31).

## prerequisites

- 011, 012, 023

## artifact contract

### Files removed

- `src/substrate/topology/builder.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/topology/builder.py`

Remove `builder.py` from `topology/` in the FORM target tree.

### Content assertions

- `sh -c '! test -f src/substrate/topology/builder.py'`
- `sh -c '! git grep -n TopologyBuilder -- src/substrate'`
- `sh -c '! git grep -n topology.builder -- src/substrate pyproject.toml'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## notes

Deck tests-other removes or rewrites `tests/topology/test_builder_equivalence.py` in the same build order stretch before this card, or that test is built after src and fails until then.

## self-review checklist

- [x] One module.