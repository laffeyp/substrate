---
id: 344
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 344 — the Event's face drops `Subscription`

## scope

`event/__init__.py` stops giving `Subscription`, and `tests/event/test_event_types.py` loses the test of that class.

## prerequisites

- 333, 336, 337 (the other tests that imported it)
- 340 (substrate-ui's boundary and tests)
- 342, 343 (the View and the package root)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/event/__init__.py`
- `tests/event/test_event_types.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every other name of the face stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/__init__.py`
- `tests/event/test_event_types.py`

### Edits

**`src/substrate/event/__init__.py`**, lines 3–5. Old:

```python
"""The Event part: the Event, the lifecycle events, the kinds and the deprecated Subscription."""

from .event import BlobRef, Event, ProducerRef, Subscription
```

New:

```python
"""The Event part: the Event, the lifecycle events and the kinds."""

from .event import BlobRef, Event, ProducerRef
```

**`src/substrate/event/__init__.py`**, lines 75–77. Old:

```python
    "RunStarted",
    "Subscription",
    "TerminationMatched",
```

New:

```python
    "RunStarted",
    "TerminationMatched",
```

**`tests/event/test_event_types.py`**, lines 3–8. Old:

```python
"""Tests the Event, ProducerRef, BlobRef and Subscription types."""

import msgspec
import pytest

from substrate.event import BlobRef, Event, ProducerRef, Subscription
```

New:

```python
"""Tests the Event, ProducerRef and BlobRef types."""

import msgspec
import pytest

from substrate.event import BlobRef, Event, ProducerRef
```

**`tests/event/test_event_types.py`**, lines 48–55. Old:

```python
def test_subscription_defaults_empty_and_is_empty():
    s = Subscription()
    assert s.kinds == frozenset() and s.producers == frozenset()
    assert s.is_empty()
    assert not Subscription(kinds=frozenset({"CountReached"})).is_empty()


def test_decode_validation_raises_validationerror():
```

New:

```python
def test_decode_validation_raises_validationerror():
```

### Content assertions

- `sh -c '! grep -niw subscription src/substrate/event/__init__.py tests/event/test_event_types.py'`
- `sh -c '! git grep -lw Subscription -- "*.py" ":(exclude)process" | grep -v "^src/substrate/event/event.py$"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py tests/event/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py tests/event/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the face states the names its package gives.
- 8: the docstring says what the package holds.

## done criteria

Of the Python files outside `process/`, `event/event.py` alone names `Subscription`, and nothing uses it there. `process/WORKING_AGREEMENT.md` names it until card 346.

## notes

One test is removed, `test_subscription_defaults_empty_and_is_empty`. The ground is the plan's row for pass 3, "`Subscription` … Removed": the test cannot outlive the class, which card 345 removes. Its cases:

| Case of the removed test | Place |
| --- | --- |
| a `Subscription` made with no arguments has two empty sets | none: it is the default of a field of the class, and goes with it |
| one that names nothing is empty | `test_a_view_that_listens_to_nothing_is_refused` in `tests/runtime/test_robustness_failures.py`, and the cases `view "deaf"`, `trigger` and `route` of `test_a_topology_no_run_can_drive_is_refused` in `tests/topology/test_validate.py` |
| one that names a kind is not empty | `test_a_part_may_listen_to_an_event_the_run_emits` in `tests/topology/test_validate.py`, for a Trigger and a Route; for a View, every run of a Topology that has one, since a run calls `validate()` first |

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
