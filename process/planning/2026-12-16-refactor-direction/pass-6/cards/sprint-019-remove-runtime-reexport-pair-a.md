---
id: 019
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 019 — first pair of `runtime/` re-export modules go

## scope

Remove `runtime/exceptions.py` and `runtime/run_result.py`; callers use `record/exceptions`, `topology/run_result`, and `bus/phase`.

## prerequisites

- 010, 011
- 020 (`producer/embedded.py` no longer imports `runtime.run_result`)
- 022 (`runtime/external_event.py` is gone; `runtime/__init__.py` no longer imports `exceptions` or `run_result`)

## artifact contract

### Files removed

- `src/substrate/runtime/exceptions.py`
- `src/substrate/runtime/run_result.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (drop both lines under `runtime/`)

### Edits

`git rm src/substrate/runtime/exceptions.py src/substrate/runtime/run_result.py`

### Content assertions

- `sh -c '! test -f src/substrate/runtime/exceptions.py && ! test -f src/substrate/runtime/run_result.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## notes

Card 020 has already removed `producer/embedded.py`. Card 022 has already rewritten `runtime/__init__.py` so it does not import these two modules.

## self-review checklist

- [x] Two files, one concept.