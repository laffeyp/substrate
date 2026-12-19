---
id: 215
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 215 — the budget tests read the Producer

## scope

`tests/runtime/test_budget.py` reads a `Budget` from the Producer of a validated Topology, and `tests/runtime/test_budget_wall_seconds.py` validates its two Topologies. Neither file names the `Registration` or its module.

## prerequisites

- 069 (puts `Budget` and `Cap` in `producer/producer.py`)
- 132 (gives the Topology `validate`)
- 135 (changes `test_budget_wall_seconds.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/producer.py`
- `src/substrate/topology/topology.py`
- `tests/runtime/test_budget.py`
- `tests/runtime/test_budget_wall_seconds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_budget.py`
- `tests/runtime/test_budget_wall_seconds.py`

### Edits

**`tests/runtime/test_budget.py`**, lines 3–91. Old:

```python
"""Tests that a Producer Budget and its Caps reach the registration unchanged and are frozen."""

from __future__ import annotations

from msgspec import Struct

from substrate.topology.registration import Budget, Cap
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.topology.registration import ProducerKindReg


class _Note(Struct, frozen=True):
    text: str


async def _noop_producer(_inp):  # type: ignore[no-untyped-def]
    if False:
        yield


def _registration(budget: Budget | None = None) -> ProducerKindReg:
    noop = Producer(_noop_producer, (_Note,), budget=budget)
    topology = Topology(producers=(noop,), initial=(Initial(noop, input=None),))
    return topology.to_registration().producer_kinds[noop.kind]


def _build(*, budget: Budget | None = None) -> ProducerKindReg:
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        return _registration(budget)


def test_producer_kind_without_budget_stores_none() -> None:
    pkr = _build()
    assert pkr.budget is None


def test_producer_kind_with_wall_seconds_budget_round_trips() -> None:
    b = Budget(wall_seconds=Cap(limit=30.0, reason="unit-test wall cap"))
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is not None
    assert pkr.budget.wall_seconds.limit == 30.0
    assert pkr.budget.wall_seconds.reason == "unit-test wall cap"
    assert pkr.budget.event_counts is None


def test_producer_kind_with_event_counts_budget_round_trips() -> None:
    b = Budget(event_counts={"ModelUsage": Cap(limit=6, reason="matched-compute cap")})
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is None
    assert pkr.budget.event_counts is not None
    cap = pkr.budget.event_counts["ModelUsage"]
    assert cap.limit == 6
    assert cap.reason == "matched-compute cap"


def test_producer_kind_with_full_budget_round_trips() -> None:
    b = Budget(
        wall_seconds=Cap(limit=600.0, reason="per-cell wall"),
        event_counts={
            "ContainerRequested": Cap(limit=1, reason="one grade container per instance"),
            "ModelUsage": Cap(limit=7, reason="n*max_rounds+localize"),
        },
    )
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is not None
    assert pkr.budget.wall_seconds.limit == 600.0
    assert pkr.budget.wall_seconds.reason == "per-cell wall"
    assert pkr.budget.event_counts is not None
    assert pkr.budget.event_counts["ContainerRequested"].limit == 1
    assert (
        pkr.budget.event_counts["ContainerRequested"].reason == "one grade container per instance"
    )
    assert pkr.budget.event_counts["ModelUsage"].limit == 7
    assert pkr.budget.event_counts["ModelUsage"].reason == "n*max_rounds+localize"


def test_empty_budget_is_legal() -> None:
    b = Budget()
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is None
    assert pkr.budget.event_counts is None
```

New:

```python
"""Tests that a Budget and its Caps reach the Topology's Producer unchanged and are frozen."""

from __future__ import annotations

from typing import Any

from msgspec import Struct

from substrate.producer.producer import Budget, Cap, Producer
from substrate.topology.topology import Initial, Topology


class _Note(Struct, frozen=True):
    text: str


async def _noop_producer(_inp):  # type: ignore[no-untyped-def]
    if False:
        yield


def _validated_producer(budget: Budget | None = None) -> Producer[Any, Any]:
    noop = Producer(_noop_producer, (_Note,), budget=budget)
    topology = Topology(producers=(noop,), initial=(Initial(noop, input=None),))
    topology.validate()
    (producer,) = topology.producers
    return producer


def test_producer_kind_without_budget_stores_none() -> None:
    assert _validated_producer().budget is None


def test_producer_kind_with_wall_seconds_budget_round_trips() -> None:
    b = Budget(wall_seconds=Cap(limit=30.0, reason="unit-test wall cap"))
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is not None
    assert budget.wall_seconds.limit == 30.0
    assert budget.wall_seconds.reason == "unit-test wall cap"
    assert budget.event_counts is None


def test_producer_kind_with_event_counts_budget_round_trips() -> None:
    b = Budget(event_counts={"ModelUsage": Cap(limit=6, reason="matched-compute cap")})
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is None
    assert budget.event_counts is not None
    cap = budget.event_counts["ModelUsage"]
    assert cap.limit == 6
    assert cap.reason == "matched-compute cap"


def test_producer_kind_with_full_budget_round_trips() -> None:
    b = Budget(
        wall_seconds=Cap(limit=600.0, reason="per-cell wall"),
        event_counts={
            "ContainerRequested": Cap(limit=1, reason="one grade container per instance"),
            "ModelUsage": Cap(limit=7, reason="n*max_rounds+localize"),
        },
    )
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is not None
    assert budget.wall_seconds.limit == 600.0
    assert budget.wall_seconds.reason == "per-cell wall"
    assert budget.event_counts is not None
    assert budget.event_counts["ContainerRequested"].limit == 1
    assert budget.event_counts["ContainerRequested"].reason == "one grade container per instance"
    assert budget.event_counts["ModelUsage"].limit == 7
    assert budget.event_counts["ModelUsage"].reason == "n*max_rounds+localize"


def test_empty_budget_is_legal() -> None:
    b = Budget()
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is None
    assert budget.event_counts is None
```

**`tests/runtime/test_budget.py`**, lines 121–122 before the edit above. Old:

```python
def test_budget_and_cap_importable_from_kernel_topology() -> None:
    from substrate.topology.registration import Budget, Cap
```

New:

```python
def test_budget_and_cap_importable_from_kernel_topology() -> None:
    from substrate.topology import Budget, Cap
```

**`tests/runtime/test_budget.py`**, line 133 before the edits above. Old:

```python
        _registration(Budget(wall_seconds=Cap(limit=1.0, reason="test")))
```

New:

```python
        _validated_producer(Budget(wall_seconds=Cap(limit=1.0, reason="test")))
```

**`tests/runtime/test_budget.py`**, line 147 before the edits above. Old:

```python
        _registration(Budget(event_counts={"_Note": Cap(limit=6, reason="test")}))
```

New:

```python
        _validated_producer(Budget(event_counts={"_Note": Cap(limit=6, reason="test")}))
```

**`tests/runtime/test_budget.py`**, line 161 before the edits above. Old:

```python
        _registration()
```

New:

```python
        _validated_producer()
```

**`tests/runtime/test_budget_wall_seconds.py`**, line 121 before card 135. Old:

```python
        Topology(producers=(wall_only,), initial=(Initial(wall_only, None),)).to_registration()
```

New:

```python
        Topology(producers=(wall_only,), initial=(Initial(wall_only, None),)).validate()
```

**`tests/runtime/test_budget_wall_seconds.py`**, line 138 before card 135. Old:

```python
        Topology(producers=(counted,), initial=(Initial(counted, None),)).to_registration()
```

New:

```python
        Topology(producers=(counted,), initial=(Initial(counted, None),)).validate()
```

### Content assertions

- `sh -c '! grep -niE "to_registration|topology\.registration|KindReg" tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the Budget is read from the one place it is kept, the Producer.
- 21: the tests use what a run uses.

## done criteria

Both files pass and name no `Registration`.

## notes

`_build` held back warnings of the kind `UserWarning` around `_registration`. Nothing gives one, and three tests of this file hold that, so the one helper is enough.

`substrate.topology` still gives `Budget` and `Cap` (card 156), which is what the import test asks.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
