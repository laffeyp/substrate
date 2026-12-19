---
id: 071
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 071 — the standard Views are Views

## scope

`view/standard.py` gains a function for each standard View, and each returns a `View`: `kind_count`, `kind_latest`, `producer_buffer` and `started_completed_counts`, beside `kind_buffer`, which now folds without a `KindBuffer`. `InstanceCounts` is the value of the last. The five projection classes stay for the old form. `tests/view/test_standard.py` covers the five functions.

## prerequisites

- 064, 065 (the one `View`)
- 068 (runs a View itself, not what `make` returns)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/product_spec/draft8.md`, F-VIEW-2
- `src/substrate/view/standard.py`
- `src/substrate/view/view.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/record/read_model.py`, `Record.events`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `kind_buffer` keeps its signature, its View's name and the value it gives.
- `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest` and `StartedCompletedCounts` do not change.

## artifact contract

### Files created

- `tests/view/test_standard.py`

### Files modified

- `src/substrate/view/standard.py`

### Edits

**`src/substrate/view/standard.py`**, lines 3–21. Old:

```python
"""The standard Views, which fold the events of a kind or a Producer into a value."""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..utils import kebab
from .definition import View, ViewName
```

New:

```python
"""The standard Views, which fold the events of a kind or a Producer into a value."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field, replace
from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    recorded_kind,
)
from ..event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    ProducerStarted,
)
from ..producer.producer import Producer
from ..utils import kebab
from .view import View, ViewName
```

**`src/substrate/view/standard.py`**, lines 110–116 before the edit above, the end of the file. Old:

```python
def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    nm = ViewName(name.value if name is not None else f"kind-buffer-{kebab(of.__name__)}")
    return View(
        nm,
        lambda: KindBuffer(of.__name__),
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )
```

New:

```python
@dataclass(frozen=True)
class InstanceCounts:
    started: Counter[str] = field(default_factory=Counter)
    ended: Counter[str] = field(default_factory=Counter)


def _view_name(derived: str, pinned: StrEnum | None) -> ViewName:
    return ViewName(derived if pinned is None else pinned.value)


def _append_payload(payloads: list[Any], event: Event) -> list[Any]:
    payloads.append(event.payload)
    return payloads


def _append_event(events: list[Event], event: Event) -> list[Event]:
    events.append(event)
    return events


def _count_instance(counts: InstanceCounts, event: Event) -> InstanceCounts:
    instance = Counter([msgspec.to_builtins(event.payload)["producer"]["kind"]])
    if event.kind == PRODUCER_STARTED:
        return replace(counts, started=counts.started + instance)
    return replace(counts, ended=counts.ended + instance)


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    return View(
        _view_name(f"kind-buffer-{kebab(of.__name__)}", name),
        list,
        lambda payloads: msgspec.convert(payloads, tuple[of, ...]),  # type: ignore[valid-type]
        on=of,
        fold=_append_payload,
    )


def kind_count(of: type[msgspec.Struct], name: StrEnum | None = None) -> View[int]:
    return View(
        _view_name(f"kind-count-{kebab(of.__name__)}", name),
        int,
        int,
        on=of,
        fold=lambda count, _event: count + 1,
    )


def kind_latest[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[E | None]:
    return View(
        _view_name(f"kind-latest-{kebab(of.__name__)}", name),
        lambda: None,
        lambda payload: None if payload is None else msgspec.convert(payload, of),
        on=of,
        fold=lambda _previous, event: event.payload,
    )


def producer_buffer[In, Out](
    producer: Producer[In, Out], name: StrEnum | None = None
) -> View[tuple[Out, ...]]:
    emitted = {recorded_kind(event_type): event_type for event_type in producer.emits}

    def decode(events: list[Event]) -> tuple[Out, ...]:
        return tuple(msgspec.convert(event.payload, emitted[event.kind]) for event in events)

    return View(
        _view_name(f"producer-buffer-{producer.kind}", name),
        list,
        decode,
        on=producer,
        fold=_append_event,
    )


def started_completed_counts(name: StrEnum | None = None) -> View[InstanceCounts]:
    return View(
        _view_name("started-completed-counts", name),
        InstanceCounts,
        lambda counts: counts,
        on=(ProducerStarted, ProducerCompleted, ProducerFailed, ProducerCancelled),
        fold=_count_instance,
    )
```

**`tests/view/test_standard.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the value of each standard View after the events it listens to."""

from enum import StrEnum

import msgspec
import pytest
from msgspec import Struct

from substrate.event import Event, ProducerRef
from substrate.event.kinds import recorded_kind
from substrate.event.lifecycle import ProducerCompleted, ProducerFailed, ProducerStarted
from substrate.producer.producer import Producer
from substrate.view.standard import (
    kind_buffer,
    kind_count,
    kind_latest,
    producer_buffer,
    started_completed_counts,
)


class Draft(Struct, frozen=True):
    text: str


class Note(Struct, frozen=True):
    text: str


class _Name(StrEnum):
    DRAFTS = "drafts"


async def writer(_input):
    yield Draft(text="a")
    yield Note(text="b")


_WRITER = Producer(writer, (Draft, Note))


def _event(content):
    kind = recorded_kind(type(content))
    return Event(
        seq=0,
        kind=kind,
        schema=f"{kind}@1",
        producer=None,
        t=0.0,
        payload=msgspec.to_builtins(content),
    )


def _value_after(view, *contents):
    folded = view.for_new_run()
    for content in contents:
        folded.update(_event(content))
    return folded.value()


def test_a_kind_buffer_holds_every_event_of_the_type_in_order():
    assert _value_after(kind_buffer(Draft), Draft("a"), Draft("b")) == (Draft("a"), Draft("b"))


def test_a_kind_count_counts_the_events():
    assert _value_after(kind_count(Draft), Draft("a"), Draft("b")) == 2


def test_a_kind_latest_holds_the_last_event():
    assert _value_after(kind_latest(Draft), Draft("a"), Draft("b")) == Draft("b")


def test_a_kind_latest_is_none_before_the_first_event():
    assert kind_latest(Draft).value() is None


def test_a_producer_buffer_gives_each_event_its_own_type():
    contents = (Draft("a"), Note("b"), Draft("c"))

    assert _value_after(producer_buffer(_WRITER), *contents) == contents


def test_a_producer_buffer_listens_to_the_producer():
    assert producer_buffer(_WRITER).subscription.producers == {"writer"}


def test_started_and_ended_instances_are_counted_by_producer_kind():
    scout = ProducerRef(kind="scout", instance="01S")
    judge = ProducerRef(kind="judge", instance="01J")

    counts = _value_after(
        started_completed_counts(),
        ProducerStarted(producer=scout),
        ProducerStarted(producer=scout),
        ProducerStarted(producer=judge),
        ProducerCompleted(producer=scout),
        ProducerFailed(producer=judge, error="boom"),
    )

    assert counts.started == {"scout": 2, "judge": 1}
    assert counts.ended == {"scout": 1, "judge": 1}


@pytest.mark.parametrize(
    ("view", "name"),
    [
        (kind_buffer(Draft), "kind-buffer-draft"),
        (kind_count(Draft), "kind-count-draft"),
        (kind_latest(Draft), "kind-latest-draft"),
        (producer_buffer(_WRITER), "producer-buffer-writer"),
        (started_completed_counts(), "started-completed-counts"),
        (kind_count(Draft, _Name.DRAFTS), "drafts"),
    ],
)
def test_a_standard_view_is_named_for_what_it_folds_unless_a_name_is_given(view, name):
    assert view.wire_name == name
```

### Content assertions

- `sh -c 'test "$(grep -cE "^def (kind_buffer|kind_count|kind_latest|producer_buffer|started_completed_counts)" src/substrate/view/standard.py)" -eq 5'`
- `test -s tests/view/test_standard.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/standard.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/standard.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/topology tests/record tests/examples tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `tests/topology` and `tests/examples` run topologies whose Triggers read `kind_buffer`.

## rules

- 12: `Counter`, `dataclasses.replace` and `recorded_kind` do the work; `_view_name` joins the one rule the five names share.
- 13: five Views differ in their fold, and the fold is a function given to one class.
- 16: the counts have a type with two named fields, not a mapping with two known keys.
- 21: each test gives a View events and reads its value.

## done criteria

Each View that F-VIEW-2 names has a function that returns a `View`.

## notes

**Names.** The four new functions follow `kind_buffer`, which is public: what is folded, then how. `kind_latest` is F-VIEW-2's "per-kind-latest" and `started_completed_counts` its "started/completed counts per kind".

**`InstanceCounts`** has `started` and `ended`, the words of `StartedCompletedCounts`: an instance ends when it completes, fails or is cancelled.

**`_count_instance` calls `to_builtins`** because a lifecycle payload has two forms: during a run the Bus gives a View a dict, and `Record.events()`, which `view_at` folds, gives the Struct. `StartedCompletedCounts` reads only the dict and counts nothing under `view_at`.

**`_append_payload` and `_append_event` change the list they are given and return it**, which rule 14 would otherwise keep apart. A fold that returned a new list would copy the whole history at every event, quadratic time over a run. The change stays inside one View: `for_new_run()` calls `make`, here `list`, so each run folds into its own list, and `decode` gives the reader a tuple.

`kind_buffer` decodes its whole list when it is read, as it does today, so a payload that does not decode still fails in the Predicate that reads it and not in the View.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
