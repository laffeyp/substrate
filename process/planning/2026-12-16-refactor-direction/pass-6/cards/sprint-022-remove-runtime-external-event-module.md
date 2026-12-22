---
id: 022
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 022 — `runtime/external_event.py` goes

## scope

Remove the deprecated external-event implementation; `append_input` and input Producers replaced it in pass 3.

## prerequisites

- 010, 021

## artifact contract

### Files removed

- `src/substrate/runtime/external_event.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/runtime/external_event.py`

### Content assertions

- `sh -c '! test -f src/substrate/runtime/external_event.py'`
- `sh -c '! git grep -n external_event -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/at_rest.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_composition.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## notes

Deck tests-runtime retargets tests that imported `append_at_rest` from here.

## self-review checklist

- [x] One substantive module.