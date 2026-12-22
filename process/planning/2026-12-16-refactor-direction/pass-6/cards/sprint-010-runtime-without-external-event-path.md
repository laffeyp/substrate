---
id: 010
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 010 — `Runtime` drops the external-event path

## scope

`topology/runtime.py` keeps `run`, `resume_with`, `start_producer`, and `cancel_producer`. It removes `inject_event`, `resume(..., resume_event=)`, and all use of `ExternalEvent` / `runtime/external_event.py`. Resumed runs accept only `Initial` via `resume_with` (and `Topology.resume`).

## prerequisites

- 008 (no `baseline` on `RunStarted`; `runtime.py` no longer passes `baseline=`)
- 009 (no `topology.baseline`)
- 262 (`src/substrate_command_line/resume.py` no longer calls `Runtime.resume(..., resume_event=)`; that file is in the mypy set)

## context_files

- `src/substrate/topology/runtime.py` as cards 008–009 leave those files
- `src/substrate/topology/run_start.py` (`initial_start`, `prepare_outside_start`)
- `src/substrate/bus/resolution.py` (`ExternalEmission` — no longer used here)

## signal contract

### Emits

- none — behavior-preserving for the `Initial` path

### Invariants

- `Runtime.run` on a held instance stays (T0).
- `start_producer` still uses `prepare_outside_start` and the Bus queue.

## artifact contract

### Files modified

- `src/substrate/topology/runtime.py`

### Edits

1. Delete `from ..runtime.external_event import ExternalEvent`.
2. Delete methods `inject_event` and `async def resume(self, topology, *, resume_event: object)`.
3. Change `_drive` parameter `resumed_by` to `Initial[Any] | None` only.
4. Change `_resume_bootstrap` to take `resumed_by: Initial[Any]`; call `initial_start(live.record, resumed_by)` only, then `live.bus.process(message)`. Do not call `prepare_outside_start`: that is `start_producer` (`runtime.py:150`), not resume. Today's `Initial` resume path is `initial_start` only (`runtime.py:367`).
5. Delete `_message_from_outside` or reduce it to wrapping `initial_start` only.
6. `_run_started` already has no `baseline=` argument (card 008). Do not re-edit that call.
7. Remove unused imports (`ExternalEmission` if nothing in this file still needs it).

### Content assertions

- `sh -c '! git grep -n ExternalEvent -- src/substrate/topology/runtime.py'`
- `sh -c '! git grep -n inject_event -- src/substrate/topology/runtime.py'`
- `sh -c '! git grep -n resume_event -- src/substrate/topology/runtime.py'`
- `sh -c '! git grep -n external_event -- src/substrate/topology/runtime.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/runtime/test_runtime.py`, `tests/runtime/test_cancel_producer.py`, or `tests/runtime/test_input_isolation.py` on this card: they import `substrate.topology.definition`, which card 017 has already removed. Those files retarget in cards 041–042.

## notes

`tests/runtime/test_inject_event.py`, `test_resume.py`, and `test_external_event.py` move to `Initial` in deck tests-runtime (041+). This card runs only tests that do not depend on the removed API.

## self-review checklist

- [x] Prerequisites quote 008–009.
- [x] One file, one concept.