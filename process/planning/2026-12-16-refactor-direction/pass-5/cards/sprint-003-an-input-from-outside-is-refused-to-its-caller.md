---
id: 003
status: pending
phase: 5
pass_kind: functional
---

# Sprint 003 — an input from outside is refused to its caller

## scope

`src/substrate/topology/run_start.py` gains `prepare_outside_start(record, initial) -> ProducerStart`. It prepares the start of a Producer that code outside a run starts, and raises `RegistrationError` when the input cannot be recorded. `initial_start` keeps what it does: for a run's own initial Producer it returns the failure as an event.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The core" under "What pass 5 changes"
- `src/substrate/topology/run_start.py`
- `src/substrate/producer/start.py`
- `tests/topology/test_run_start.py`

## signal contract

### Emits

- none; the function writes no event

### Consumes

- the files under `context_files`

### Invariants

- `initial_start` gives what it gives today for every input.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/run_start.py`
- `tests/topology/test_run_start.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`src/substrate/topology/run_start.py`**, lines 3–13. Old:

```python
"""How a run opens: the start of an initial Producer, and what a resumed run takes back."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from ..event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from ..producer.start import ProducerStart, prepare_start
```

New:

```python
"""How a Producer starts without a Trigger, and what a resumed run takes back."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from msgspec import MsgspecError

from ..event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from ..exceptions import InputTypeError, RegistrationError
from ..producer.start import ProducerStart, prepare_start
```

**`src/substrate/topology/run_start.py`**, lines 30–42. Old:

```python
def initial_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart | InputBuildFailed:
    try:
        return prepare_start(
            record,
            initial.producer.kind,
            initial.input,
            trigger_id=INITIAL_TRIGGER_ID,
            firing_key=INITIAL_TRIGGER_ID,
        )
    except Exception as exc:  # noqa: BLE001 — an input that cannot be recorded is recorded as such
        return InputBuildFailed(
            trigger_id=INITIAL_TRIGGER_ID, firing_key=INITIAL_TRIGGER_ID, error=describe_error(exc)
        )
```

New:

```python
def initial_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart | InputBuildFailed:
    try:
        return _prepare(record, initial)
    except Exception as exc:  # noqa: BLE001 — an input that cannot be recorded is recorded as such
        return InputBuildFailed(
            trigger_id=INITIAL_TRIGGER_ID, firing_key=INITIAL_TRIGGER_ID, error=describe_error(exc)
        )


def prepare_outside_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart:
    try:
        return _prepare(record, initial)
    except (InputTypeError, MsgspecError, TypeError) as error:
        raise RegistrationError(
            f'the input of "{initial.producer.kind}" cannot be recorded: {describe_error(error)}'
        ) from error


def _prepare(record: RecordWriter, initial: Initial[Any]) -> ProducerStart:
    return prepare_start(
        record,
        initial.producer.kind,
        initial.input,
        trigger_id=INITIAL_TRIGGER_ID,
        firing_key=INITIAL_TRIGGER_ID,
    )
```

**`tests/topology/test_run_start.py`**, lines 3–13. Old:

```python
"""Tests the start of an initial Producer and what a resumed run takes from its record."""

import pytest

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.topology.run_start import RestoredRun, initial_start, restore_run
from substrate.topology.topology import Initial
```

New:

```python
"""Tests the start of a Producer without a Trigger and what a resumed run takes back."""

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.topology.run_start import (
    RestoredRun,
    initial_start,
    prepare_outside_start,
    restore_run,
)
from substrate.topology.topology import Initial


class Topic(Struct, frozen=True):
    name: str
```

**`tests/topology/test_run_start.py`**, line 54. Old:

```python
def test_an_empty_record_restores_nothing():
```

New:

```python
def test_a_start_from_outside_is_the_start_of_an_initial_producer(record):
    start = prepare_outside_start(record, Initial(_WRITER, {"topic": "tides"}))

    assert start.fired.trigger_id == start.fired.firing_key == INITIAL_TRIGGER_ID
    assert start.producer.kind == "writer"
    assert start.input == {"topic": "tides"}


@pytest.mark.parametrize("given", [object(), float("nan"), Topic(name=1)])
def test_an_outside_input_that_cannot_be_recorded_is_refused_by_name(record, given):
    with pytest.raises(RegistrationError, match='the input of "writer" cannot be recorded'):
        prepare_outside_start(record, Initial(_WRITER, given))


def test_an_empty_record_restores_nothing():
```

### Content assertions

- `grep -q "^def prepare_outside_start(record: RecordWriter, initial: Initial\[Any\]) -> ProducerStart:" src/substrate/topology/run_start.py`
- `sh -c 'test "$(grep -c "prepare_start(" src/substrate/topology/run_start.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/run_start.py tests/topology/test_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/run_start.py tests/topology/test_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_run_start.py tests/test_structure.py` returns 0

## observation contract

The three inputs of the new test are the observation: a value no record takes, a number with no canonical form, and an event whose field has the wrong type.

## rules

- 12: it uses `prepare_start`, `describe_error`, `InputTypeError` and `RegistrationError`; the call to `prepare_start` stands once, in `_prepare`.
- 14: one function answers with an event and the other raises; no flag chooses between them.
- 19: the three errors a bad input gives are caught by name, and the cause is kept. An error of the disk passes on.

## done criteria

Code outside a run learns at once that its input is refused, and why.

## notes

`prepare_start` raises `InputTypeError` for a type or value the record refuses. It raises `MsgspecError` for a Struct whose field holds the wrong type, and `TypeError` for a Struct msgspec cannot read back, such as one with a union of two untagged Structs; a probe of msgspec showed both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
