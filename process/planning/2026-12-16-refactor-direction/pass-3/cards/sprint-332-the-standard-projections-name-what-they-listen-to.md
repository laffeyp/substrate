---
id: 332
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 332 — the standard projections name what they listen to

## scope

The five deprecated projections in `view/standard.py` state `kinds` and `producers` and hold no `Subscription`. `view_at` in `record/projections/provenance.py` finds the events a View or a projection listens to with `Dispatch`, the Bus's own rule, and names neither `Subscription` nor `ViewShape`.

## prerequisites

- 331 (a View reads `kinds` and `producers` from the projection it makes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/standard.py`
- `src/substrate/view/view.py`
- `src/substrate/record/projections/provenance.py`
- `src/substrate/bus/dispatch.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `view_at` gives the same value as before for a View and for each of the five projections.
- The five classes keep their names, their constructors, `update` and `value`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/standard.py`
- `src/substrate/record/projections/provenance.py`

### Edits

**`src/substrate/view/standard.py`**, line 15. Old:

```python
from ..event import Event, Subscription
```

New:

```python
from ..event import Event
```

**`src/substrate/view/standard.py`**, lines 34–39. Old:

```python
class BufferView:
    deterministic = True

    def __init__(self, producer: str) -> None:
        self.subscription = Subscription(producers=frozenset({producer}))
        self._items: list[Any] = []
```

New:

```python
class BufferView:
    deterministic = True
    kinds: frozenset[str] = frozenset()

    def __init__(self, producer: str) -> None:
        self.producers = frozenset({producer})
        self._items: list[Any] = []
```

**`src/substrate/view/standard.py`**, lines 48–53. Old:

```python
class KindBuffer:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._items: list[Any] = []
```

New:

```python
class KindBuffer:
    deterministic = True
    producers: frozenset[str] = frozenset()

    def __init__(self, kind: str) -> None:
        self.kinds = frozenset({kind})
        self._items: list[Any] = []
```

**`src/substrate/view/standard.py`**, lines 62–67. Old:

```python
class KindCount:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._n = 0
```

New:

```python
class KindCount:
    deterministic = True
    producers: frozenset[str] = frozenset()

    def __init__(self, kind: str) -> None:
        self.kinds = frozenset({kind})
        self._n = 0
```

**`src/substrate/view/standard.py`**, lines 76–81. Old:

```python
class PerKindLatest:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._latest: Any = None
```

New:

```python
class PerKindLatest:
    deterministic = True
    producers: frozenset[str] = frozenset()

    def __init__(self, kind: str) -> None:
        self.kinds = frozenset({kind})
        self._latest: Any = None
```

**`src/substrate/view/standard.py`**, lines 90–105. Old:

```python
class StartedCompletedCounts:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {
                    PRODUCER_STARTED,
                    PRODUCER_COMPLETED,
                    PRODUCER_FAILED,
                    PRODUCER_CANCELLED,
                }
            )
        )
        self._started: dict[str, int] = {}
        self._ended: dict[str, int] = {}
```

New:

```python
class StartedCompletedCounts:
    deterministic = True
    kinds = frozenset({PRODUCER_STARTED, PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED})
    producers: frozenset[str] = frozenset()

    def __init__(self) -> None:
        self._started: dict[str, int] = {}
        self._ended: dict[str, int] = {}
```

**`src/substrate/record/projections/provenance.py`**, lines 13–17. Old:

```python
from ...event import Event
from ...event.kinds import is_reserved
from ...exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from ...view.view import View, ViewShape
from ..read_model import Explanation, Record
```

New:

```python
from ...bus.dispatch import Dispatch
from ...event import Event
from ...event.kinds import is_reserved
from ...exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from ...view.standard import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
)
from ...view.view import View
from ..read_model import Explanation, Record
```

**`src/substrate/record/projections/provenance.py`**, line 46. Old:

```python
    view: View[Any] | ViewShape,
```

New:

```python
    view: View[Any] | BufferView | KindBuffer | KindCount | PerKindLatest | StartedCompletedCounts,
```

**`src/substrate/record/projections/provenance.py`**, lines 54–61. Old:

```python
    folded = view.for_new_run() if isinstance(view, View) else view
    subscription = folded.subscription
    for event in rec.events():
        if event.seq > seq:
            break
        if subscription.matches(event):
            folded.update(event)
    return folded.value()
```

New:

```python
    folded = view.for_new_run() if isinstance(view, View) else view
    dispatch = Dispatch((folded,), producers_of=lambda listener: listener.producers)
    for event in rec.events():
        if event.seq > seq:
            break
        if dispatch.parts_reached_by(event):
            folded.update(event)
    return folded.value()
```

### Content assertions

- `sh -c '! grep -niw subscription src/substrate/view/standard.py src/substrate/record/projections/provenance.py'`
- `sh -c '! grep -nw ViewShape src/substrate/record/projections/provenance.py'`
- `grep -q "if dispatch.parts_reached_by(event):" src/substrate/record/projections/provenance.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/standard.py src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/standard.py src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/record tests/topology tests/conformance tests/examples tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 11: how an event finds what listens to it is known in `bus/dispatch.py` alone.
- 12: `Dispatch` is used in place of `Subscription.matches`, which was a second copy of its rule: the kind, the Producer's kind, or the Producer's instance.
- 16: the parameter of `view_at` names the types it takes.

## done criteria

No module of the library but `view/view.py` and the faces uses `Subscription`, beside the example of card 335.

## notes

Two files change in one commit because `view_at` is given these projections directly: with one of the two changed alone it would look for a name the other does not have.

`view_at` takes the five projections as before. They are old forms, which stay until pass 6, and pass 6 leaves `view: View[Any]` here. Nothing in either repository gives `view_at` a projection of another class.

The layers contract puts `record/projections/` above `bus/`, and `record/projections/graph.py` already imports `bus/phase.py`. `lint-imports` runs in the commit hook.

Cards 301 to 330 may change how `Dispatch` works inside; this card uses only its constructor and `parts_reached_by`, which `bus/open_bus.py` uses the same way.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
