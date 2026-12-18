# Sprint 216 — finish `tests/kernel/test_cancel_before_start.py`

---
id: 216
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_cancel_before_start.py` imports its kinds from `substrate.event.kinds` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that creates `src/substrate/event/kinds.py`.

## context_files

- `tests/kernel/test_cancel_before_start.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_cancel_before_start.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_cancel_before_start.py`

### Edits

Lines 3–12, old:

```python
"""K354: a producer cancelled before it starts is recorded, and its run goes on.

The runtime counts a producer in flight when it creates its task, and the count falls only when
the producer's end frame is recorded. A task cancelled before its first step never runs its body,
so it wrote neither `ProducerStarted` nor `ProducerCancelled`: the count stayed up and the run
never ended. An Esc during a session turn's bootstrap does this — the cancel waits in the loop's
queue behind the bootstrap and runs before the new model task's first step (research
`RESEARCH-2026-11-18-core-stalls.md`). These tests put the cancel at that point: right after the
run creates the task, before the task runs.
"""
```

New:

```python
"""Tests that a Producer cancelled before it starts is recorded and its run still ends."""
```

Line 25, old:

```python
from substrate._support.kinds import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
```

New:

```python
from substrate.event.kinds import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
```

### Content assertions

- `grep -qxF '"""Tests that a Producer cancelled before it starts is recorded and its run still ends."""' tests/kernel/test_cancel_before_start.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_cancel_before_start.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_cancel_before_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_cancel_before_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_cancel_before_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_before_start.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `_support` module, opens with its sentence, and its tests pass.

## notes

Line 22 imports `substrate.testing_support`, which stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
