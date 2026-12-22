---
id: 008
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 008 — `RunStarted` no longer carries `baseline`

## scope

`RunStarted` in `event/lifecycle.py` drops the `baseline` field. New runs stop writing it. Decoding still accepts records that contain `baseline` (msgspec ignores unknown keys on decode).

## prerequisites

- none

## context_files

- `src/substrate/event/lifecycle.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (pass 6 baseline note)

## signal contract

### Emits

- none — behavior-preserving for readers; committed CI records regenerate in tests-other (C9 named there)

### Invariants

- `TopologyManifest` and other `RunStarted` fields unchanged.

## artifact contract

### Files modified

- `src/substrate/event/lifecycle.py`

### Edits

In class `RunStarted`, delete the field line `baseline: Any`.

### Content assertions

- `sh -c '! git grep -n baseline -- src/substrate/event/lifecycle.py'`
- `test -f src/substrate/event/lifecycle.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/lifecycle.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/lifecycle.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event/test_lifecycle_structs.py` returns 0

## rules

- 16: baseline lives in session `SessionStarted`, not duplicated on `RunStarted`.

## notes

Card 010 removes `baseline=live.topology.baseline` from `topology/runtime.py`. Card 009 removes `Topology.baseline`.

## self-review checklist

- [x] One concept, one file.