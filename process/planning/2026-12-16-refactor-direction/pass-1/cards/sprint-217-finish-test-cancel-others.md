# Sprint 217 — finish `tests/kernel/test_cancel_others.py`

---
id: 217
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_cancel_others.py` opens with one sentence saying what it tests, with no section mark or requirement number.

## prerequisites

- none

## context_files

- `tests/kernel/test_cancel_others.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_cancel_others.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_cancel_others.py`

### Edits

Lines 3–8, old:

```python
"""cancel-others TerminationPolicy path (kernel §8; F-LIFE-2).

Exercises the runtime CANCEL_OTHERS path: when a subject Producer (an adjudicator)
completes, cancel_all_others cancels the still-running others, which emit
substrate.ProducerCancelled on the log; the run continues to quiescence and finalises. The
subject is spared. This is the cancellation observability R-1 demonstrates."""
```

New:

```python
"""Tests that cancel_all_others cancels the running candidates and spares the adjudicator."""
```

### Content assertions

- `grep -qxF '"""Tests that cancel_all_others cancels the running candidates and spares the adjudicator."""' tests/kernel/test_cancel_others.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_cancel_others.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_cancel_others.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_cancel_others.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_others.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The file imports nothing from `substrate._support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
