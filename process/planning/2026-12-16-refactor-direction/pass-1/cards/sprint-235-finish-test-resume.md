# Sprint 235 — finish `tests/kernel/test_resume.py`

---
id: 235
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_resume.py` imports `RegistrationError` from `substrate.exceptions` and opens with one sentence saying what it tests, with no requirement number.

## prerequisites

- The `core` card that creates `src/substrate/exceptions.py` with `RegistrationError` in it.

## context_files

- `tests/kernel/test_resume.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_resume.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_resume.py`

### Edits

Lines 3–12, old:

```python
"""Persistent pause/resume (F-TERM-3 / F-PERS-2): a run pauses on pause_await_input,
the process/Runtime is discarded, and a FRESH Runtime.resume() reattaches to the existing
record, restores next_seq from the log tail, injects the external resume event so the
resume Trigger fires the continuation Producer, and drives to a terminal — on the SAME
dense seq sequence as the paused run.

These tests build the topology in the test module so the resume Runtime is genuinely a new
object that knows nothing of the paused run except its on-disk record (the F-PERS-2 promise:
a paused run survives on a named persistent root, resumable by a process that did not start
it)."""
```

New:

```python
"""Tests that a paused persistent run resumes in a new Runtime from its record alone."""
```

Line 21, old:

```python
from substrate.topology.registration import RegistrationError
```

New:

```python
from substrate.exceptions import RegistrationError
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import RegistrationError' tests/kernel/test_resume.py` returns 0
- `grep -qxF '"""Tests that a paused persistent run resumes in a new Runtime from its record alone."""' tests/kernel/test_resume.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_resume.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file imports `RegistrationError` from its home, opens with its sentence and its tests pass.

## notes

The file imports nothing from `substrate._support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
