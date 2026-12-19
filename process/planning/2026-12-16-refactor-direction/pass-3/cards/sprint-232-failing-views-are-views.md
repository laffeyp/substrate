---
id: 232
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 232 — the Views that fail are Views

## scope

`tests/runtime/robustness_topologies.py` and `tests/runtime/test_failure_frames.py` declare the Views that raise as a `View` with a fold that raises, in place of three projection classes.

## prerequisites

- 064, 065 (the one View)
- 140 (changes `robustness_topologies.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/view.py`
- `src/substrate/event/lifecycle.py`, `TriggerFired`
- `tests/runtime/robustness_topologies.py`
- `tests/runtime/test_failure_frames.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `RunFinalised` has the same `reason`, `view` and `error`, and the frames still match `view_failure.frames.json`.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/robustness_topologies.py`
- `tests/runtime/test_failure_frames.py`

### Edits

**`tests/runtime/robustness_topologies.py`**, lines 9–10 before card 140. Old:

```python
from substrate.event import Subscription
from substrate.producer.definition import Producer
```

New:

```python
from substrate.event.lifecycle import TriggerFired
from substrate.producer.producer import Producer
```

**`tests/runtime/robustness_topologies.py`**, lines 13–15 before card 140. Old:

```python
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Logical, PerEvent, PerKey, Trigger
from substrate.view.definition import View, ViewName
```

New:

```python
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Logical, PerEvent, PerKey, Trigger
from substrate.view.view import View, ViewName
```

**`tests/runtime/robustness_topologies.py`**, lines 212–251 before card 140. Old:

```python
class BoomView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Ok"}))

    def update(self, event):
        raise RuntimeError("view exploded")

    def value(self):
        return None


view_failure_topo = Topology(
    producers=(count_three_producer,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)


class BoomOnControlView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"substrate.TriggerFired"}))

    def update(self, event):
        raise RuntimeError("boom on control")

    def value(self):
        return None


view_failure_midcascade_topo = Topology(
    producers=(count_three_producer,),
    views=(View(ViewName("boom"), BoomOnControlView, lambda raw: raw),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)
```

New:

```python
def _failing_view(on):
    def explode(_state, _event):
        raise RuntimeError("view exploded")

    return View(ViewName("boom"), lambda: None, lambda state: state, on=on, fold=explode)


view_failure_topo = Topology(
    producers=(count_three_producer,),
    views=(_failing_view(Ok),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)


view_failure_midcascade_topo = Topology(
    producers=(count_three_producer,),
    views=(_failing_view(TriggerFired),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)
```

**`tests/runtime/test_failure_frames.py`**, lines 13–14. Old:

```python
from substrate.event import Subscription
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.record.record_reader import read_record
```

**`tests/runtime/test_failure_frames.py`**, lines 18–20. Old:

```python
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.view.definition import View, ViewName
```

New:

```python
from substrate.topology.topology import Initial, Topology
from substrate.producer.producer import Producer
from substrate.view.view import View, ViewName
```

**`tests/runtime/test_failure_frames.py`**, lines 51–71 before the edits above. Old:

```python
class _BoomView:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({"Ok"}))

    def update(self, event: object) -> None:
        raise RuntimeError("view exploded")

    def value(self) -> None:
        return None


def _view_failure_topo() -> Topology:
    p = Producer(_pinned_body("_view_failure_topo.<locals>.<lambda>"), (Ok,), name=_Kind.P)
    return Topology(
        producers=(p,),
        views=(View(ViewName("boom"), _BoomView, lambda raw: raw),),
        initial=(Initial(p, None),),
        termination=quiescence(),
    )
```

New:

```python
def _explode(_state: None, _event: object) -> None:
    raise RuntimeError("view exploded")


def _view_failure_topo() -> Topology:
    p = Producer(_pinned_body("_view_failure_topo.<locals>.<lambda>"), (Ok,), name=_Kind.P)
    boom = View(ViewName("boom"), lambda: None, lambda state: state, on=Ok, fold=_explode)
    return Topology(
        producers=(p,),
        views=(boom,),
        initial=(Initial(p, None),),
        termination=quiescence(),
    )
```

### Content assertions

- `sh -c '! grep -nE "Subscription|\.definition|class _?Boom" tests/runtime/robustness_topologies.py tests/runtime/test_failure_frames.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/robustness_topologies.py tests/runtime/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/robustness_topologies.py tests/runtime/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/runtime/test_failure_frames.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: one function makes both failing Views of the first file, which differ in what they listen to.
- 13: what differs from View to View is the fold, and it is a function.

## done criteria

No file of `tests/runtime/` but `test_robustness_failures.py` defines a projection of its own.

## notes

The second View of `robustness_topologies.py` said "boom on control" when it failed. No test reads that text (`git grep -n "boom on control" -- tests`), so both say "view exploded".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
