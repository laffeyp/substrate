---
id: 021
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 021 — `runtime/execution.py` and `runtime/lifecycle_events.py` go

## scope

Remove the last re-export modules under `runtime/` before `external_event.py` and the package `__init__.py`.

## prerequisites

- 020

## artifact contract

### Files removed

- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/lifecycle_events.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/runtime/execution.py src/substrate/runtime/lifecycle_events.py`

### Content assertions

- `sh -c '! git grep -n runtime.execution -- src/substrate'`
- `sh -c '! git grep -n runtime.lifecycle_events -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 mypy` returns 0
Do not pytest `tests/event/test_lifecycle_structs.py` on this card: `_manifest()` still has `"baseline": None` until card 251.

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] Two files; follows embedded removal.