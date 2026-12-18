---
id: 091
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 091 — Ctx is built from the event, the Views and the staged messages

## scope

`Ctx` in `trigger/context.py` is constructed as `Ctx(event, on, views, staged)` and holds those four values. Until card 100 its first argument may also be a `TriggerContext`, which `_lower` in `topology/definition.py` still passes. The typed tests of `tests/topology/test_joins.py` build the new form.

## prerequisites

- none in this group; built after the cards of `events`

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/trigger/context.py`
- `src/substrate/route/route.py`
- `src/substrate/view/definition.py`
- `src/substrate/topology/definition.py`, lines 245–250
- `tests/topology/test_joins.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `c.event`, `c.seq`, `c.producer`, `c[view]` and `c[slot]` give what they give today.
- The payload is decoded each time `c.event` is read, not when the `Ctx` is built.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/context.py`
- `tests/topology/test_joins.py`

### Edits

**`src/substrate/trigger/context.py`**, lines 7–9. Old:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload
```

New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, overload
```

**`src/substrate/trigger/context.py`**, lines 27–55 before the edit above, the end of the file. Old:

```python
class Ctx[E]:
    def __init__(self, raw: Any, on: type[E]) -> None:
        self._raw = raw
        self._on = on

    @property
    def event(self) -> E:
        return msgspec.convert(self._raw.event.payload, self._on)

    @property
    def seq(self) -> int:
        return int(self._raw.event.seq)

    @property
    def producer(self) -> ProducerRef | None:
        p = self._raw.event.producer
        return p if p is None else p

    @overload
    def __getitem__[T](self, key: "View[T]") -> T: ...

    @overload
    def __getitem__[S](self, key: "Slot[S]") -> S | None: ...

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, Slot):
            raw = self._raw.staged.get(key.wire_name)
            return None if raw is None else key.decode(raw)
        return key.decode(self._raw.views[key.wire_name].value())
```

New:

```python
class Ctx[E]:
    def __init__(
        self,
        event: Event | TriggerContext,
        on: type[E],
        views: Mapping[str, ViewShape] = MappingProxyType({}),
        staged: Mapping[str, Any] = MappingProxyType({}),
    ) -> None:
        if isinstance(event, TriggerContext):
            views, staged, event = event.views, event.staged, event.event
        self._event = event
        self._on = on
        self._views = views
        self._staged = staged

    @property
    def event(self) -> E:
        return msgspec.convert(self._event.payload, self._on)

    @property
    def seq(self) -> int:
        return self._event.seq

    @property
    def producer(self) -> ProducerRef | None:
        return self._event.producer

    @overload
    def __getitem__[T](self, key: View[T]) -> T: ...

    @overload
    def __getitem__[S](self, key: Slot[S]) -> S | None: ...

    def __getitem__(self, key: View[Any] | Slot[Any]) -> object:
        if isinstance(key, Slot):
            message = self._staged.get(key.wire_name)
            return None if message is None else key.decode(message)
        return key.decode(self._views[key.wire_name].value())
```

**`tests/topology/test_joins.py`**, lines 8–13. Old:

```python
from msgspec import Struct

from substrate.topology.join import Join
from substrate.trigger import Ctx
```

New:

```python
from msgspec import Struct

from substrate.event import Event
from substrate.topology.join import Join
from substrate.trigger import Ctx
```

**`tests/topology/test_joins.py`**, lines 53–54 before the edit above. Old:

```python
def _join(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)
```

New:

```python
def _context(view: str, items: list[dict[str, Any]], on: type) -> Ctx[Any]:
    event = Event(
        seq=0,
        kind=on.__name__,
        schema=f"{on.__name__}@1",
        producer=None,
        t=0.0,
        payload=items[-1],
    )
    return Ctx(event, on, {view: SimpleNamespace(value=lambda: items)}, {})


def _join(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)
```

**`tests/topology/test_joins.py`**, lines 72–74 before the edits above. Old:

```python
    assert not j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
    items.append(_verdict(1, 2))
    assert j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
```

New:

```python
    assert not j.ready_in(_context("verdicts", items, Verdict))
    items.append(_verdict(1, 2))
    assert j.ready_in(_context("verdicts", items, Verdict))
```

**`tests/topology/test_joins.py`**, line 84. Old:

```python
    assert j.group_in(Ctx(_raw(items, items[4]), Verdict)) == [items[0], items[2], items[4]]
```

New:

```python
    assert j.group_in(_context("verdicts", items, Verdict)) == [items[0], items[2], items[4]]
```

**`tests/topology/test_joins.py`**, line 98, the end of the file. Old:

```python
    assert j.group_in(Ctx(context, dict)) == items
```

New:

```python
    assert j.group_in(_context("items", items, dict)) == items
```

### Content assertions

- `sh -c '! grep -n "_raw" src/substrate/trigger/context.py'`
- `sh -c 'test "$(grep -c "Ctx(" tests/topology/test_joins.py)" = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/runtime/test_runtime.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 15: the context is complete once constructed, with its event, its event type, its Views and its staged messages.
- 16: each value has its type where it was `raw: Any`, `event: Event`, `views: Mapping[str, ViewShape]`.
- 17: `message` is the word the Bus uses for what a Route stages; `raw` did not say what the value was.

## done criteria

`Ctx` holds no raw context, and `tests/topology/test_joins.py` builds it from an `Event`.

## notes

`MappingProxyType({})` is an immutable default, which ruff's `B006` accepts; both defaults go with the old form in card 100. In the tuple assignment `event` is last, so the other two attributes are read while it is still a `TriggerContext`, for Python and for `mypy`.

`int(...)` around `seq` and the test of `p` in `producer` did nothing: `Event.seq` is an `int` and `Event.producer` is already `ProducerRef | None`. The implementation of `__getitem__` returns `object`; callers see the two overloads, whose results `mypy` requires to fit it. `View` and `ViewShape` stay under `TYPE_CHECKING`; they serve annotations only, and the module holds `from __future__ import annotations`.

A View or a Slot is looked up when it is asked for, so a View the Topology does not declare still raises `KeyError` there, and a Slot with nothing staged still gives `None`.

From this commit until card 109 is committed, `tests/orchestration/session/test_scripted_session_declaration.py` of substrate-ui fails: it gives a registered Trigger an object of its own with `event`, `views` and `staged`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
