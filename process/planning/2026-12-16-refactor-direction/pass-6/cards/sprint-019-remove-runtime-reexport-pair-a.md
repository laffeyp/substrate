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

Card 020 removes `producer/embedded.py` before card 021 removes `runtime/execution.py`.

## self-review checklist

- [x] Two files, one concept.