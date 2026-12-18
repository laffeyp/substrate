# Sprint 224 — finish `tests/kernel/test_failure_frames.py`

---
id: 224
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_failure_frames.py` imports `ViewName` from `substrate.view.definition` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that defines `ViewName` in `src/substrate/view/definition.py`.

## context_files

- `tests/kernel/test_failure_frames.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_failure_frames.py`

### Invariants

- The committed fixtures under `tests/fixtures/characterization/` do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_failure_frames.py`

### Edits

Lines 3–18, old:

```python
"""Sprint 367 — frame-stream pins for the three KERNEL-INTERNAL failure terminals.

Card 361 pinned the two application-surfaced failure paths (`cli_failure`,
`fragment_source_failure`). The kernel's own failure terminals were not pinned: the
RunFinalised a View raising in `update()` writes (`_view_failure`), the one a
writer-internal raise writes (`RunTerminator.record_kernel_error`), and the one a run that goes
quiescent under a never-finalising policy writes (`RunTerminator.fail_stuck_quiescent`).

Stage 4 (card 367) routes all three through the one `AppendCycle._append`, so these pins
guard that the unification left every frame byte-identical. Each pins the whole frame stream
of a deterministic provoker against a committed fixture, using 359's comparator via the 361
helper — the comparator ignores the per-run metadata (`t`, `run_id`, instance ULIDs) and
sentinels the error repr, so these pure in-memory topologies need no normalization beyond the
361 convention. A planted change to a failure frame makes the comparison non-empty
(`test_planted_change_to_a_failure_frame_is_caught`).
"""
```

New:

```python
"""Tests the run records of a View failure, a kernel error and a stuck run against fixtures."""
```

Lines 35–36, old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `grep -qxF '"""Tests the run records of a View failure, a kernel error and a stuck run against fixtures."""' tests/kernel/test_failure_frames.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_failure_frames.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_failure_frames.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

Line 41 finds the fixtures from `parents[1]`, the `tests/` folder. The form moves the file to `tests/runtime/`, the same depth, so the path holds after the move.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
