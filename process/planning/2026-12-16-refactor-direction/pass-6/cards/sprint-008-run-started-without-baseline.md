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
- `src/substrate/topology/runtime.py` (`RunStarted(..., baseline=live.topology.baseline)`)
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (pass 6 baseline note)

## signal contract

### Emits

- none — behavior-preserving for readers; committed CI records regenerate in tests-other (C9 named there)

### Invariants

- `TopologyManifest` and other `RunStarted` fields unchanged.

## artifact contract

### Files modified

- `src/substrate/event/lifecycle.py`
- `src/substrate/topology/runtime.py`

### Edits

In class `RunStarted`, delete the field line `baseline: Any`.

In `topology/runtime.py`, in `_run_started`, delete the keyword `baseline=live.topology.baseline` from the `RunStarted(...)` call. Card 010 still removes `inject_event` / `resume_event=`; it does not repeat this keyword.

### Content assertions

- `sh -c '! git grep -n baseline -- src/substrate/event/lifecycle.py'`
- `test -f src/substrate/event/lifecycle.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/lifecycle.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/lifecycle.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0

Do not pytest `tests/event/test_lifecycle_structs.py` on this card: `_manifest()` still has `"baseline": None` until card 251. Do not pytest `tests/record/test_unsupported_frame_version.py`: it still passes `baseline=None` until card 253.

## rules

- 16: baseline lives in session `SessionStarted`, not duplicated on `RunStarted`.

## notes

This card removes the `baseline=` keyword from `topology/runtime.py` so new `RunStarted` construction does not raise after the field is gone. Card 009 removes `Topology.baseline`. Card 251 rewrites the lifecycle fixture.

## self-review checklist

- [x] Two files, one concept (`RunStarted.baseline` gone from the struct and from the constructor call).