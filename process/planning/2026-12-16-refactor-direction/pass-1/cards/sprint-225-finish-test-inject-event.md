# Sprint 225 — finish `tests/kernel/test_inject_event.py`

---
id: 225
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_inject_event.py` imports `RegistrationError` from `substrate.exceptions` and opens with one sentence saying what it tests, without the phase and item numbers.

## prerequisites

- The `core` card that creates `src/substrate/exceptions.py` with `RegistrationError` in it.

## context_files

- `tests/kernel/test_inject_event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_inject_event.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_inject_event.py`

### Edits

Lines 3–11, old:

```python
"""Runtime.inject_event — peer to cancel_producer on the daemon-facing surface.

Where cancel_producer stops a live Producer, inject_event records an external
decision on the run's record so triggers subscribed to its kind fire. The frame
appends with producer=null (externally supplied, same as the resume path in
_resume_bootstrap). This is the primitive Phase-8 item 7 uses to write
InterruptRequested onto a live session record; item 8's ToolProgress emission
uses the same primitive from the tool runner's worker thread.
"""
```

New:

```python
"""Tests `Runtime.inject_event`: an external event lands with no producer and fires its Trigger."""
```

Line 29, old:

```python
from substrate.topology.registration import RegistrationError
```

New:

```python
from substrate.exceptions import RegistrationError
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import RegistrationError' tests/kernel/test_inject_event.py` returns 0
- `grep -qxF '"""Tests `Runtime.inject_event`: an external event lands with no producer and fires its Trigger."""' tests/kernel/test_inject_event.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_inject_event.py` returns 0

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
