# Sprint 242 — finish `tests/kernel/test_runtime_liveness.py`

---
id: 242
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_runtime_liveness.py` imports its kinds, run states, failure reasons and `RegistrationError` from the modules that define them, and opens with one sentence saying what it tests.

## prerequisites

- 012 (creates `src/substrate/event/kinds.py`)
- 013 (defines `RunStatus` and `RunPhase` in `src/substrate/runtime/run_result.py`)
- 014 (defines `RunFailureReason` in `src/substrate/runtime/lifecycle_events.py`)
- 031 (defines `RegistrationError` in `src/substrate/exceptions.py`)

## context_files

- `tests/kernel/test_runtime_liveness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_runtime_liveness.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_runtime_liveness.py`

### Edits

Lines 3–12, old:

```python
"""Kernel sprint 251: runtime liveness and one copy of each rule.

Each test is one lens-audit finding:
- F016: `cancel_producer` returns the instance's real parent, not None;
- F018: a relative and an absolute spelling of one record root find the same live runtime;
- F024: `Budget.event_counts` stops a Producer at its cap (it was stored and only warned about);
- F028: a factory that raises when built is refused at registration, not swallowed;
- F037: one subscription rule, on `Subscription.matches`;
- F022, F033: one copy of the run-outcome and run-failure strings.
"""
```

New:

```python
"""Tests cancellation, event-count caps, factory refusal, subscription matching and run outcomes."""
```

Line 24, old:

```python
from substrate._support.kinds import PRODUCER_FAILED, PRODUCER_STARTED, RunFailureReason, RunStatus
```

New:

```python
from substrate.event.kinds import PRODUCER_FAILED, PRODUCER_STARTED
```

Line 28, old:

```python
from substrate.topology.registration import Budget, Cap, RegistrationError
```

New:

```python
from substrate.exceptions import RegistrationError
from substrate.topology.registration import Budget, Cap
```

Line 34, old:

```python
from substrate._support.kinds import RunPhase
```

New:

```python
from substrate.runtime.lifecycle_events import RunFailureReason
from substrate.runtime.run_result import RunPhase, RunStatus
```

### Content assertions

- `grep -qxF '"""Tests cancellation, event-count caps, factory refusal, subscription matching and run outcomes."""' tests/kernel/test_runtime_liveness.py` returns 0
- `grep -qxF 'from substrate.runtime.run_result import RunPhase, RunStatus' tests/kernel/test_runtime_liveness.py` returns 0
- `grep -qxF 'from substrate.exceptions import RegistrationError' tests/kernel/test_runtime_liveness.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_runtime_liveness.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime_liveness.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

The old docstring's F018 line describes a test that is not in this file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
