---
id: 080
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 080 — one rule says what a part's `on` means

## scope

`event/kinds.py` gains two functions beside `recorded_kind`. `sources_in(on)` gives what an `on` names, one thing or several, always as a tuple. `recorded_kinds(event_types)` gives the kinds that several event types are recorded under. `tests/event/test_kinds.py` covers both. The View, the Trigger and the Route call them from cards 064, 066 and 073.

This card is built before card 064.

## prerequisites

- 009 (adds `recorded_kind` and creates `tests/event/test_kinds.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Subscription`
- `src/substrate/event/kinds.py`
- `src/substrate/trigger/definition.py`, `_on_kinds`
- `src/substrate/route/route.py`, `_on_kinds`
- `tests/event/test_kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `event/kinds.py` imports nothing from the library.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/kinds.py`
- `tests/event/test_kinds.py`

### Edits

**`src/substrate/event/kinds.py`**, lines 3–7, as card 009 leaves the file. Old:

```python
"""The kind an event type is recorded under, and the reserved lifecycle kinds and versions."""

from __future__ import annotations

VOCAB_VERSION = "0.8"
```

New:

```python
"""The kinds of event types, what an `on` names, and the reserved lifecycle kinds and versions."""

from __future__ import annotations

from collections.abc import Iterable

VOCAB_VERSION = "0.8"
```

**`src/substrate/event/kinds.py`**, lines 50–52, the end of the file, as card 009 leaves it and before the edit above. Old:

```python
def recorded_kind(event_type: type) -> str:
    declared = getattr(event_type, "wire_kind", None)
    return declared if isinstance(declared, str) else event_type.__name__
```

New:

```python
def recorded_kind(event_type: type) -> str:
    declared = getattr(event_type, "wire_kind", None)
    return declared if isinstance(declared, str) else event_type.__name__


def recorded_kinds(event_types: Iterable[type]) -> frozenset[str]:
    return frozenset(recorded_kind(event_type) for event_type in event_types)


def sources_in[S](on: S | tuple[S, ...]) -> tuple[S, ...]:
    return on if isinstance(on, tuple) else (on,)
```

**`tests/event/test_kinds.py`**, lines 3–8, as card 009 writes them. Old:

```python
"""Tests the kind an event type is recorded under."""

from msgspec import Struct

from substrate.event.kinds import PRODUCER_COMPLETED, recorded_kind
from substrate.event.lifecycle import ProducerCompleted
```

New:

```python
"""Tests the kinds event types are recorded under, and what an `on` names."""

from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    recorded_kind,
    recorded_kinds,
    sources_in,
)
from substrate.event.lifecycle import ProducerCompleted
```

**`tests/event/test_kinds.py`**, the end of the file, as card 009 writes it. Old:

```python
def test_a_field_named_wire_kind_does_not_name_the_kind():
    assert recorded_kind(CableLaid) == "CableLaid"
```

New:

```python
def test_a_field_named_wire_kind_does_not_name_the_kind():
    assert recorded_kind(CableLaid) == "CableLaid"


def test_several_event_types_give_the_kind_of_each():
    assert recorded_kinds((CountReached, ProducerCompleted)) == {"CountReached", PRODUCER_COMPLETED}


def test_an_on_that_names_one_source_gives_a_tuple_of_it():
    assert sources_in(CountReached) == (CountReached,)


def test_an_on_that_names_several_sources_gives_them_in_order():
    assert sources_in((CountReached, CableLaid)) == (CountReached, CableLaid)
```

### Content assertions

- `grep -q "^def recorded_kinds(event_types: Iterable\[type\]) -> frozenset\[str\]:$" src/substrate/event/kinds.py`
- `grep -q "^def sources_in\[S\](on: S | tuple\[S, ...\]) -> tuple\[S, ...\]:$" src/substrate/event/kinds.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/kinds.py tests/event/test_kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/kinds.py tests/event/test_kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_structure.py` returns 0

## observation contract

None; no code calls the two functions until card 064.

## rules

- 11: what an `on` means is one decision, and one module holds it.
- 12: the Trigger, the Route and the View would each write it out; all three change for the same reason.
- 21: each test names one behavior and calls the function.

## done criteria

`sources_in` and `recorded_kinds` exist in `event/kinds.py` and are tested.

## notes

`sources_in` is generic because a Trigger and a Route listen to event types, and a View also to Producers. The number is out of order because the card was cut from card 066 after the review: with the View, the Trigger and the Route it would change more than two files.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
