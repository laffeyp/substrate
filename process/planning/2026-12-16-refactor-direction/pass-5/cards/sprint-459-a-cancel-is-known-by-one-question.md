---
id: 459
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 459 — a cancel is known by one question

*Committed in substrate-ui.*

## scope

`cancel_wait.py` asks of each event "is this the cancel waited for" in one function, and no boolean chooses the question by its place. `runtime_setup.py` opens with a docstring.

## prerequisites

- 448 (the interrupt whose answer this reads)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_inputs/cancel_wait.py`
- `topologies/session/session_inputs/interrupt.py`, as card 448 leaves it
- `topologies/session/turn_execution/runtime_setup.py`
- `tests/orchestration/inputs/test_cancel_wait.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `cancel_and_wait` and `CancelOutcome` keep their names, parameters and fields.
- The record is read once and then on from where the reader stood; `attach` stays a name of the module, because a test counts its reads there.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_inputs/cancel_wait.py`
- `topologies/session/turn_execution/runtime_setup.py`

### Edits

**`topologies/session/session_inputs/cancel_wait.py`**. Old:

```python
def _cancels_instance(envelope: dict[str, Any], instance: str) -> bool:
    producer = (envelope.get("payload") or {}).get("producer")
    return isinstance(producer, dict) and producer.get("instance") == instance


def _wait_for_cancel(
    record_root: Path, cursor: int, pending: bool, instance: str, max_wait: float
) -> bool:
    follower = attach(record_root)
    deadline = time.monotonic() + max_wait
    while True:
        for envelope in _new_envelopes(follower):
            if envelope.get("kind") != PRODUCER_CANCELLED or int(envelope["seq"]) <= cursor:
                continue
            if pending or _cancels_instance(envelope, instance):
                return True
        remaining = deadline - time.monotonic()
```

New:

```python
def _is_cancel_of(envelope: dict[str, Any], instance: str | None) -> bool:
    if envelope.get("kind") != PRODUCER_CANCELLED:
        return False
    cancelled = (envelope.get("payload") or {}).get("producer") or {}
    return instance is None or cancelled.get("instance") == instance


def _wait_for_cancel(record_root: Path, cursor: int, instance: str | None, max_wait: float) -> bool:
    follower = attach(record_root)
    deadline = time.monotonic() + max_wait
    while True:
        if any(
            int(envelope["seq"]) > cursor and _is_cancel_of(envelope, instance)
            for envelope in _new_envelopes(follower)
        ):
            return True
        remaining = deadline - time.monotonic()
```

Old:

```python
        landed = _wait_for_cancel(
            record_root, cursor, pending, str(reference.get("instance", "")), max_wait
        )
```

New:

```python
        instance = None if pending else str(reference.get("instance", ""))
        landed = _wait_for_cancel(record_root, cursor, instance, max_wait)
```

**`topologies/session/turn_execution/runtime_setup.py`**. Old:

```python
from __future__ import annotations

from pathlib import Path
from substrate import Runtime
```

New:

```python
"""The Runtime of a session's turn, and how long one of its Predicates may take."""

from __future__ import annotations

from pathlib import Path

from substrate import Runtime
```

### Content assertions

- `sh -c '! grep -nE "pending: bool," topologies/session/session_inputs/cancel_wait.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_inputs topologies/session/turn_execution` returns 0
- `uv run --project . ruff format --check topologies/session/session_inputs topologies/session/turn_execution` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/session_inputs/cancel_wait.py topologies/session/turn_execution/runtime_setup.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_inputs/cancel_wait.py topologies/session/turn_execution/runtime_setup.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/inputs tests/orchestration/turns tests/orchestration/test_modules_import_alone.py tests/test_server_session_interrupt.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_cancel_wait.py` waits for a cancel that lands at once, for one that never lands, and for one the loop could not take yet.

## rules

- 14: no boolean switches a function between two questions; with no instance named, any cancel is the one.

## done criteria

Ruff finds nothing in the two modules.

## notes

A pending interrupt does not know yet which Producer it will cancel, so any cancel after the request is its own.

`CancelOutcome` is the module's older `@dataclass` and stays until the annotations come out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
