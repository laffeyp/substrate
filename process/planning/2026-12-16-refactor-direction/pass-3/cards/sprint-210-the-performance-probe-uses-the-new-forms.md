---
id: 210
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 210 — the performance probe measures the new forms

## scope

`conformance/performance.py` builds its reference topology from `kind_count` Views and Predicates and runs it with `Topology.run`. It names no projection class, no `ViewShape` and no old module path.

## prerequisites

- 064, 071 (the View and `kind_count`)
- 067, 073 (the Predicate and the Trigger that takes its name)
- 138, 148 (give the Topology its Bus and its `run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, the gate of pass 3
- `src/substrate/conformance/performance.py`
- `src/substrate/view/standard.py`
- `src/substrate/predicate/predicate.py`
- `src/substrate/topology/topology.py`
- `tests/conformance/test_performance.py`

## signal contract

### Emits

- none — the same events are appended, in the same number

### Consumes

- the files under `context_files`

### Invariants

- The reference shape stays: ten event types, one View for each, five Triggers for each, none of which fires.
- `measure_append_rate(root, burst=...)` gives the rate and the number of frames.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/performance.py`

### Edits

**`src/substrate/conformance/performance.py`**, lines 5–89. Old:

```python
from __future__ import annotations

import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.event.kinds import PRODUCER_COMPLETED
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.termination.recipes import threshold_count
from substrate.view.standard import KindCount
from ..topology.definition import Initial, Topology
from ..producer.definition import Producer
from ..trigger import Trigger
from ..view.definition import View, ViewName, ViewShape
from ..record.record_writer import NoFsync

_BURST = 20_000


_KINDS = 10
_TRIGGERS_PER_KIND = 5
_BEAT_TYPES: tuple[type, ...] = tuple(
    type(f"Beat{i}", (Struct,), {"__annotations__": {"n": int}}, frozen=True) for i in range(_KINDS)
)


def _kind_count(kind: str) -> Callable[[], ViewShape]:
    return lambda: KindCount(kind)


def _identity(raw: Any) -> Any:
    return raw


def _never(j: int) -> Callable[[Any], bool]:

    def never(_c: Any) -> bool:
        return False

    never.__name__ = f"never{j}"
    return never


def _reference_topology(burst: int) -> Topology:

    async def beater(_input: Any) -> AsyncIterator[Any]:
        types = _BEAT_TYPES
        for n in range(burst):
            yield types[n % _KINDS](n=n)

    beater_p: Producer[Any, Any] = Producer(beater, tuple(_BEAT_TYPES), deterministic=True)
    views: list[View[Any]] = []
    triggers: list[Trigger[Any, Any]] = []
    for i, bt in enumerate(_BEAT_TYPES):
        kind = bt.__name__
        views.append(View(ViewName(f"v{i}"), _kind_count(kind), _identity))
        for j in range(_TRIGGERS_PER_KIND):
            triggers.append(
                Trigger(
                    on=bt,
                    start=beater_p,
                    when=_never(j),
                    input=lambda c: None,
                    policy=PerEvent(),
                )
            )
    return Topology(
        producers=(beater_p,),
        views=tuple(views),
        triggers=tuple(triggers),
        initial=(Initial(beater_p, None),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topo = _reference_topology(burst)
    started = time.perf_counter()
    await Runtime(root, fsync=NoFsync(), admission=4096).run(topo)
    elapsed = time.perf_counter() - started
```

New:

```python
from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import defstruct

from ..event.kinds import PRODUCER_COMPLETED
from ..predicate.predicate import Predicate
from ..producer.producer import Producer
from ..record.record_reader import read_record
from ..record.record_writer import NoFsync
from ..termination.recipes import threshold_count
from ..topology.topology import Initial, Topology
from ..trigger import Trigger
from ..view.standard import kind_count

_BURST = 20_000


_KINDS = 10
_TRIGGERS_PER_KIND = 5
_BEAT_TYPES = tuple(defstruct(f"Beat{i}", [("n", int)], frozen=True) for i in range(_KINDS))


def _never(number: int) -> Predicate[Any]:

    def never(_context: Any) -> bool:
        return False

    never.__name__ = f"never{number}"
    return Predicate(never)


def _reference_topology(burst: int) -> Topology:

    async def beater(_input: Any) -> AsyncIterator[Any]:
        for n in range(burst):
            yield _BEAT_TYPES[n % _KINDS](n=n)

    beat_producer: Producer[Any, Any] = Producer(beater, _BEAT_TYPES, deterministic=True)
    return Topology(
        producers=(beat_producer,),
        views=tuple(kind_count(beat_type) for beat_type in _BEAT_TYPES),
        triggers=tuple(
            Trigger(
                on=beat_type,
                start=beat_producer,
                when=_never(number),
                input=lambda context: None,
            )
            for beat_type in _BEAT_TYPES
            for number in range(_TRIGGERS_PER_KIND)
        ),
        initial=(Initial(beat_producer, None),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topo = _reference_topology(burst)
    started = time.perf_counter()
    await topo.run(root, fsync=NoFsync(), admission=4096)
    elapsed = time.perf_counter() - started
```

### Content assertions

- `sh -c '! grep -nE "KindCount|ViewShape|Runtime|\.definition|execution" src/substrate/conformance/performance.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/performance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/performance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/conformance/test_performance.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `test_perf_probe_runs_and_reports_a_real_number` runs the probe.

## rules

- 12: `kind_count`, `Predicate` and msgspec's `defstruct` replace a projection factory, an identity function and a hand-made call of `type`.
- 14: the topology is stated in one expression, not collected in two lists.
- 17: one thing is one word, `beat`, and `number` tells one Predicate from the next.

## done criteria

Check 15 measures a run of the forms the library now has.

## notes

The plan's gate asks that conformance cover the new forms, and this is its check of their cost. A View's update and a Predicate's answer are each one Python call more than before, on a path where each event meets one View and five Predicates.

Each Trigger needs a Predicate with a name of its own, because the five on one event type start one Producer and the name is what tells their ids apart. `PerEvent` is the default policy.

The Views are now named `kind-count-beat0` and so on, where they were `v0`. No record of the probe is committed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
