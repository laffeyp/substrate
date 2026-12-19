---
id: 075
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 075 — the face of `trigger/` names the new modules, and the Trigger has its tests

## scope

`trigger/__init__.py` takes its names from `trigger/trigger.py` and `predicate/predicate.py`; the twelve names stay. A new file, `tests/trigger/test_trigger.py`, covers how a Trigger's id follows from its Predicate and which kinds it listens to.

## prerequisites

- 067, 073, 074 (create the two modules and empty the two old ones)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/predicate/predicate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.trigger.__all__` holds the same twelve names.

## artifact contract

### Files created

- `tests/trigger/test_trigger.py`

### Files modified

- `src/substrate/trigger/__init__.py`

### Edits

**`src/substrate/trigger/__init__.py`**, lines 5–7. Old:

```python
from ..predicate.definition import Predicate
from .context import Ctx
from .definition import (
```

New:

```python
from ..predicate.predicate import Predicate
from .context import Ctx
from .trigger import (
```

**`tests/trigger/test_trigger.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the id a Trigger takes from its Predicate and the kinds it listens to."""

import pytest
from msgspec import Struct

from substrate.event.lifecycle import ProducerFailed
from substrate.predicate.predicate import Predicate
from substrate.producer.producer import Producer
from substrate.trigger import Trigger


class Draft(Struct, frozen=True):
    words: int


class Verdict(Struct, frozen=True):
    accepted: bool


async def judge(_draft):
    yield Verdict(accepted=True)


def is_long(context):
    return context.event.words > 100


def is_short(context):
    return context.event.words < 10


def _judging(on=Draft, **when):
    return Trigger(on=on, start=Producer(judge, (Verdict,)), input=lambda c: c.event, **when)


@pytest.mark.parametrize("when", [Predicate(is_long), is_long])
def test_a_trigger_id_holds_the_name_of_its_predicate(when):
    assert _judging(when=when).id == "judge-is-long-on-draft"


@pytest.mark.parametrize(
    "when", [Predicate(is_long) | Predicate(is_short), Predicate(lambda c: True), lambda c: True]
)
def test_a_predicate_without_a_name_adds_nothing_to_the_id(when):
    assert _judging(when=when).id == "judge-on-draft"


def test_a_trigger_without_a_predicate_is_named_for_its_producer_and_event():
    assert _judging().id == "judge-on-draft"


def test_a_trigger_listens_to_the_recorded_kinds_of_its_event_types():
    trigger = _judging(on=(Draft, ProducerFailed))

    assert trigger.kinds == {"Draft", "substrate.ProducerFailed"}
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.trigger as face; raise SystemExit(len(face.__all__) != 12 or face.Trigger.__module__ != 'substrate.trigger.trigger')"`
- `test -s tests/trigger/test_trigger.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/__init__.py tests/trigger/test_trigger.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/__init__.py tests/trigger/test_trigger.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/topology/test_typed_topology.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 5: the face takes its names from the modules that define them.
- 10: the test folder is named for the package.
- 21: each test declares a Trigger and reads what it says of itself.

## done criteria

The face of `trigger/` names no old module, and the id of a Trigger is tested for each form of `when`.

## notes

The test passes a bare function too, because the old form works until pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
