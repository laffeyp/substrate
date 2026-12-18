# Sprint 233 — finish `tests/kernel/test_producer_timeout_error.py`

---
id: 233
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_producer_timeout_error.py` imports `PRODUCER_FAILED` from `substrate.event.kinds` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that creates `src/substrate/event/kinds.py`.

## context_files

- `tests/kernel/test_producer_timeout_error.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_producer_timeout_error.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_producer_timeout_error.py`

### Edits

Lines 3–10, old:

```python
"""A Producer whose own code raises TimeoutError fails like any other Producer.

asyncio.TimeoutError IS the builtin TimeoutError on 3.11+. The runtime caught it for the wall
budget and asserted a budget existed, so a socket or urllib timeout in a Producer without a
budget raised AssertionError: no ProducerFailed was recorded and the run never quiesced (lens
audit F014, reproduced by scratchpad/probe_runtime.py: the record stopped at ProducerStarted and
the run was alive at 15 s). With a budget, the same timeout was reported as a budget breach.
"""
```

New:

```python
"""Tests that a Producer whose own code raises TimeoutError fails like any other Producer."""
```

Line 20, old:

```python
from substrate._support.kinds import PRODUCER_FAILED
```

New:

```python
from substrate.event.kinds import PRODUCER_FAILED
```

### Content assertions

- `grep -qxF '"""Tests that a Producer whose own code raises TimeoutError fails like any other Producer."""' tests/kernel/test_producer_timeout_error.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_producer_timeout_error.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_producer_timeout_error.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_producer_timeout_error.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_producer_timeout_error.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_producer_timeout_error.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
