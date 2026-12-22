---
id: 009
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 009 — `Topology` drops `Fragment`, `external`, and `baseline`

## scope

`topology/topology.py` keeps named-class composition via `includes` only. `Fragment`, `as_fragment`, the `external` tuple field, and `baseline` go. `_emitted_kinds` counts only Producer-declared events (and lifecycle kinds). `namespaced` no longer passes `external`.

## prerequisites

- 011 (`src/substrate/__init__.py` no longer imports `Fragment`)
- 012 (`topology/__init__.py` no longer imports `Fragment`)
- 017 (`topology/definition.py` is gone, so it no longer imports `Fragment`)

## context_files

- `src/substrate/topology/topology.py`
- `src/substrate/producer/input_producer.py` (pattern for outside events)
- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md` (comment 4)

## signal contract

### Emits

- none — behavior-preserving

### Invariants

- `Topology(..., includes=(child,))` still merges producers, views, triggers, routes from children.
- `async def run` and `async def resume` with `Initial` stay.

## artifact contract

### Files modified

- `src/substrate/topology/topology.py`

### Edits

1. Update module docstring to one sentence without "Fragment".
2. Delete the entire `Fragment` class and `as_fragment` method on `Topology`.
3. Remove fields `baseline` and `external` from `Topology` and their use in `namespaced`.
4. In `__post_init__`, stop iterating `"external"` when merging `includes`; only `producers`, `views`, `triggers`, `routes`.
5. In `_emitted_kinds`, use `return recorded_kinds(declared).union(LIFECYCLE_KINDS)` with no `external`.
6. In `_refuse_unless_emitted` error text, keep the existing hint about `input_producer`.

### Content assertions

- `sh -c '! git grep -n Fragment -- src/substrate/topology/topology.py'`
- `sh -c '! git grep -n as_fragment -- src/substrate/topology/topology.py'`
- `sh -c '! git grep -n "\\bbaseline\\b" -- src/substrate/topology/topology.py'`
- `sh -c '! git grep -n "\\bexternal\\b" -- src/substrate/topology/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/topology/test_composition.py` or `tests/topology/test_typed_topology.py` on this card: they still import `Fragment` and assert `baseline` / `external=` until cards 093–095.

## rules

- 11, 12: composition uses `includes` and `topology_producer`, not `Fragment`.
- 16: baseline is not stored on `Topology`.

## notes

Tests that still import `Fragment` are retargeted in deck tests-other.

## self-review checklist

- [x] One file, one concept.