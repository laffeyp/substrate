---
id: 064
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 064 — the View is one class

## scope

`view/view.py` is created and holds `View` as one class: what it listens to (`on`), `update(event)` and `value()`, with its fold given as a function. `for_new_run()` gives the same View with nothing folded yet. The old form, `View(name, make, decode)` with a `make` that builds a separate projection, still works through the same class. `tests/view/test_view.py` covers both forms. `view/definition.py` keeps its own `View` until card 065.

## prerequisites

- 061 (creates `producer/producer.py`)
- 080 (adds `sources_in` and `recorded_kinds`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, direction 21
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the View
- `docs/specs/technical_spec/draft6.md`, §16, `class View`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py`
- `src/substrate/event/event.py`
- `src/substrate/event/kinds.py`
- `src/substrate/producer/producer.py`

## signal contract

### Emits

- none — no run uses the new class until card 065

### Consumes

- the files under `context_files`

### Invariants

- A View and an old projection both satisfy `ViewShape`.
- `View(name, make, decode, namespace)` takes the same four positions as the old declaration.

## artifact contract

### Files created

- `src/substrate/view/view.py`
- `tests/view/test_view.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/view/view.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""View, a deterministic fold of the events it listens to into one typed value."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Any, NewType, Protocol, Self, runtime_checkable

from ..event import Event, Subscription
from ..event.kinds import recorded_kinds, sources_in
from ..producer.producer import Producer

ViewName = NewType("ViewName", str)

type Source = type[Any] | Producer[Any, Any]


@runtime_checkable
class ViewShape(Protocol):
    @property
    def subscription(self) -> Subscription: ...

    @property
    def deterministic(self) -> bool: ...

    def update(self, event: Event) -> None: ...
    def value(self) -> object: ...


@dataclass(eq=False)
class View[T]:
    name: ViewName
    make: Callable[[], Any]
    decode: Callable[[Any], T]
    namespace: str | None = None
    on: Source | tuple[Source, ...] = ()
    fold: Callable[[Any, Event], Any] | None = None
    deterministic: bool = True
    _state: Any = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if bool(self.on) is (self.fold is None):
            raise ValueError(f'view "{self.name}": `on` and `fold` are given together')
        self._state = self.make()

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")

    @property
    def subscription(self) -> Subscription:
        if self.fold is None:
            projected: Subscription = self._state.subscription
            return projected
        sources = sources_in(self.on)
        return Subscription(
            kinds=recorded_kinds(source for source in sources if isinstance(source, type)),
            producers=frozenset(source.kind for source in sources if isinstance(source, Producer)),
        )

    def for_new_run(self) -> Self:
        return replace(self)

    def update(self, event: Event) -> None:
        if self.fold is None:
            self._state.update(event)
        else:
            self._state = self.fold(self._state, event)

    def value(self) -> T:
        return self.decode(self._state.value() if self.fold is None else self._state)
```

**`tests/view/test_view.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the View: what it listens to, its fold, its value, and a fresh one for each run."""

import pytest
from msgspec import Struct

from substrate.event import Event, Subscription
from substrate.event.lifecycle import ProducerStarted
from substrate.producer.producer import Producer
from substrate.view.view import View, ViewName


class Reading(Struct, frozen=True):
    celsius: int


async def sensor(_input):
    yield Reading(celsius=20)


def _reading(celsius):
    return Event(
        seq=0,
        kind="Reading",
        schema="Reading@1",
        producer=None,
        t=0.0,
        payload={"celsius": celsius},
    )


def _warmest(on=Reading):
    return View(
        ViewName("warmest"),
        lambda: None,
        lambda celsius: celsius,
        on=on,
        fold=lambda warmest, event: max(event.payload["celsius"], warmest or 0),
    )


class _ReadingCount:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Reading"}))
        self._count = 0

    def update(self, event):
        self._count += 1

    def value(self):
        return self._count


def test_a_view_folds_each_event_into_its_value():
    view = _warmest()

    for celsius in (18, 24, 21):
        view.update(_reading(celsius))

    assert view.value() == 24


def test_a_view_for_a_new_run_has_folded_nothing():
    view = _warmest()
    view.update(_reading(24))

    fresh = view.for_new_run()

    assert fresh.value() is None
    assert view.value() == 24


def test_a_run_s_view_leaves_the_declared_view_empty():
    declared = _warmest()

    declared.for_new_run().update(_reading(24))

    assert declared.value() is None


def test_a_view_listens_to_event_types_and_producers():
    view = _warmest(on=(Reading, ProducerStarted, Producer(sensor, (Reading,))))

    assert view.subscription == Subscription(
        kinds=frozenset({"Reading", "substrate.ProducerStarted"}),
        producers=frozenset({"sensor"}),
    )


def test_a_view_that_folds_must_say_what_it_listens_to():
    with pytest.raises(ValueError, match="given together"):
        _warmest(on=())


def test_a_view_that_listens_must_say_how_it_folds():
    with pytest.raises(ValueError, match="given together"):
        View(ViewName("readings"), list, tuple, on=Reading)


def test_the_old_form_folds_through_the_projection_it_makes():
    view = View(ViewName("readings"), _ReadingCount, str)

    view.update(_reading(18))
    view.update(_reading(24))

    assert view.subscription == Subscription(kinds=frozenset({"Reading"}))
    assert view.value() == "2"
    assert view.for_new_run().value() == "0"
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
  view/
    __init__.py
    definition.py
    standard.py
```

New:

```
  view/
    __init__.py
    definition.py
    standard.py
    view.py
```

### Content assertions

- `test -s src/substrate/view/view.py`
- `test -s tests/view/test_view.py`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.view.standard import KindCount; from substrate.view.view import ViewShape; raise SystemExit(not isinstance(KindCount('Reading'), ViewShape))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 11: a caller gives a View its events and reads its value; how the state is kept is behind those two.
- 12: the class uses `sources_in`, `recorded_kinds`, `Producer.kind` and `dataclasses.replace`.
- 14: the bad declaration raises first.
- 15: a View has its state once it is constructed, and only `update` changes it.
- 21: the tests give events and read values.

## done criteria

`View` in `view/view.py` folds, answers and starts afresh, in the new form and the old.

## notes

**Why a fold and not a subclass.** Technical spec §16 gives the View its subscription, `update(event)` and `value()`. Direction 21 says every part is "an instance of a class substrate ships" and only the topology is subclassed. So the two parts that differ from View to View, the empty state and the fold, are given to the constructor: `make`, which has the place it had, and `fold`. `topologies/session/views/projections.py` in substrate-ui already writes one so, `self._state = advance(self._state, event)`.

**One constructor for both forms.** The old form passes no `fold`. Then the state is the projection that `make` builds, and `on` is that projection's subscription. In pass 6 the three branches on `fold is None` go and `on` and `fold` become required.

**`ViewShape`** has its two data members as properties here, because a View gives them without a setter. It is the type of the old projection, `docs/api.md` marks it deprecated with the old form (card 078), and it goes with it in pass 6.

**`Subscription`** is returned for the Bus and the run, which read it today. The group `run` reads `on` in its place.

A View is compared by identity (`eq=False`) because it holds state. Until now two Views were equal when their functions were the same objects, which no two separate declarations are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
