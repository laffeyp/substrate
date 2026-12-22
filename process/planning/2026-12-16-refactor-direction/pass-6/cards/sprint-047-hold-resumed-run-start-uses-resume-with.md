---
id: 047
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 047 — hold-resumed-run-start uses resume_with

## scope

`tests/runtime/test_hold_resumed_run_start.py` resumes a paused run with `resume_with` and an input `Producer`, not `resume_event=`.

## prerequisites

- 041
- 081 (`tests.support.pause_resume` exports `approver`; no `external=`)

## context_files

- `tests/runtime/test_external_event.py` as card 046 leaves it (`_resumable_pause`, `_APPROVAL_INPUTS`)
- `tests/runtime/test_hold_resumed_run_start.py` as card 041 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both test names unchanged; they still patch `hold_resumed_run_start` through `runtime_faults`.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_hold_resumed_run_start.py`

After the imports from `tests.support.pause_resume`, add `approver` to that import (card 081 exports it). Add:

```python
from substrate.topology.topology import Initial
```

Keep `Topology` only if a type annotation on `_resumable_pause` needs it; otherwise drop it (F401).

Do not add a second `input_producer(ApprovalGranted)`: after 081, `pause_resume_topology` already holds `approver` of that kind.

Add module-level helper (after `HOLD_SECONDS`):

```python
def _resumable_pause() -> Topology:
    return pause_resume_topology
```

In `_paused_then_resumed`, replace the `resume` call:

Old:

```python
    resumed = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
```

New:

```python
    resumed = await Runtime(root, persistent=True).resume_with(
        _resumable_pause(),
        Initial(approver, ApprovalGranted(approved=True)),
    )
```

Replace `run(pause_resume_topology)` with `run(_resumable_pause())` in the same function.

### Content assertions

- `sh -c '! grep -n resume_event tests/runtime/test_hold_resumed_run_start.py'` exits 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_hold_resumed_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_hold_resumed_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_hold_resumed_run_start.py` returns 0

## observation contract

None.

## rules

- 12: same `approver` from `tests.support.pause_resume` as card 046; no second `input_producer(ApprovalGranted)`.

## done criteria

The hold test uses only `resume_with` for resumption.

## self-review checklist

- [x] One file.