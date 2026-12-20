---
id: 342
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 342 — that a Budget gives no warning is tested once

## scope

One test in `tests/runtime/test_budget.py` asks that no Budget gives a warning, for the five declarations that five tests of two files ask about today. Both files import at their top, and name an error with `Error`.

## prerequisites

- 112 (changes an import of `test_budget_wall_seconds.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_budget.py`
- `tests/runtime/test_budget_wall_seconds.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every declaration tested today for a warning is tested after; the notes name each.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_budget.py`
- `tests/runtime/test_budget_wall_seconds.py`

### Edits

**`test_budget.py`**. Old:

```python
from typing import Any

from msgspec import Struct

from substrate.producer.producer import Budget, Cap, Producer
```

New:

```python
import warnings
from collections.abc import AsyncIterator
from typing import Any

import pytest
from msgspec import Struct

import substrate.topology
from substrate.producer.producer import Budget, Cap, Producer
```

Old:

```python
async def _noop_producer(_inp):  # type: ignore[no-untyped-def]
    if False:
        yield
```

New:

```python
async def _noop_producer(_input: object) -> AsyncIterator[_Note]:
    return
    yield
```

Old:

```python
    b = Budget(wall_seconds=Cap(limit=10.0, reason="test"))
    try:
        b.wall_seconds = Cap(limit=20.0, reason="mutated")  # type: ignore[misc]
    except AttributeError as exc:
        assert "immutable type: 'Budget'" in str(exc)
    else:
        raise AssertionError("Budget should be frozen; mutation should raise AttributeError")


def test_cap_frozen() -> None:
    c = Cap(limit=10.0, reason="original")
    try:
        c.reason = "mutated"  # type: ignore[misc]
    except AttributeError as exc:
        assert "immutable type: 'Cap'" in str(exc)
    else:
        raise AssertionError("Cap should be frozen; mutation should raise AttributeError")
```

New:

```python
    b = Budget(wall_seconds=Cap(limit=10.0, reason="test"))

    with pytest.raises(AttributeError, match="immutable type: 'Budget'"):
        b.wall_seconds = Cap(limit=20.0, reason="mutated")  # type: ignore[misc]


def test_cap_frozen() -> None:
    c = Cap(limit=10.0, reason="original")

    with pytest.raises(AttributeError, match="immutable type: 'Cap'"):
        c.reason = "mutated"  # type: ignore[misc]
```

Old:

```python
def test_budget_and_cap_importable_from_kernel_topology() -> None:
    from substrate.topology import Budget, Cap

    assert isinstance(Budget, type)
    assert isinstance(Cap, type)


def test_wall_seconds_budget_no_longer_warns_after_sprint_199() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _validated_producer(Budget(wall_seconds=Cap(limit=1.0, reason="test")))
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"wall_seconds-only Budget must not warn after Sprint 199; got {budget_warnings}"
    )


def test_event_counts_budget_registers_without_a_warning() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _validated_producer(Budget(event_counts={"_Note": Cap(limit=6, reason="test")}))
    matching = [
        w
        for w in caught
        if "event_counts" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not matching, [str(w.message) for w in matching]


def test_no_warning_when_no_budget_declared() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _validated_producer()
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"expected no budget-related warning for a plain producer_kind; got {budget_warnings}"
    )
```

New:

```python
def test_the_topology_package_gives_the_budget_and_the_cap_of_the_producer() -> None:
    assert substrate.topology.Budget is Budget
    assert substrate.topology.Cap is Cap


@pytest.mark.parametrize(
    "budget",
    [
        None,
        Budget(wall_seconds=Cap(limit=30.0, reason="test")),
        Budget(event_counts={"_Note": Cap(limit=6, reason="test")}),
    ],
    ids=["no budget", "wall_seconds", "event_counts"],
)
def test_declaring_a_budget_gives_no_warning(budget: Budget | None) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        _validated_producer(budget)
```

**`test_budget_wall_seconds.py`**. Old:

```python
import asyncio
import warnings

from msgspec import Struct
```

New:

```python
import asyncio

from msgspec import Struct
```

Old:

```python
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        sleeper = Producer(
            _sleeper_1s,
            (_Tick,),
            budget=Budget(wall_seconds=Cap(limit=cap_s, reason=reason)),
        )
    return Topology(
```

New:

```python
    sleeper = Producer(
        _sleeper_1s,
        (_Tick,),
        budget=Budget(wall_seconds=Cap(limit=cap_s, reason=reason)),
    )
    return Topology(
```

Old:

```python

    class _Boom(RuntimeError):
        pass

    async def _bugger(_inp):
        raise _Boom("bug")
        yield

    bugger = Producer(_bugger, (_Tick,))
    topo = Topology(
        producers=(bugger,),
        initial=(Initial(bugger, None),),
        termination=quiescence(),
    )
```

New:

```python
    async def _raises(_input):
        raise RuntimeError("bug")
        yield

    raising = Producer(_raises, (_Tick,))
    topo = Topology(
        producers=(raising,),
        initial=(Initial(raising, None),),
        termination=quiescence(),
    )
```

Old:

```python
def test_declaring_only_wall_seconds_no_longer_warns():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        wall_only = Producer(
            _fast_tick, (_Tick,), budget=Budget(wall_seconds=Cap(limit=30.0, reason="test"))
        )
        Topology(producers=(wall_only,), initial=(Initial(wall_only, None),)).validate()
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"wall_seconds-only Budget should not warn after Sprint 199; got {budget_warnings}"
    )


def test_declaring_event_counts_does_not_warn():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        counted = Producer(
            _fast_tick,
            (_Tick,),
            budget=Budget(event_counts={"_Tick": Cap(limit=10, reason="test")}),
        )
        Topology(producers=(counted,), initial=(Initial(counted, None),)).validate()
    matching = [
        w
        for w in caught
        if "event_counts" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not matching, [str(w.message) for w in matching]


async def test_read_record_carries_typed_error(tmp_path):
```

New:

```python
async def test_read_record_carries_typed_error(tmp_path):
```

### Content assertions

- `sh -c '! grep -niE "sprint|_Boom|raise AssertionError|^ +import " tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py'`
- `grep -q "def test_declaring_a_budget_gives_no_warning" tests/runtime/test_budget.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: five tests of one behavior are one test with its cases; `pytest.raises` does what `try` and `else` did.
- 21: a test is named for the behavior, not for the sprint that made it.
- 6: the error of one test needs no class of its own.

## done criteria

A Budget that gives a `UserWarning` fails one test, which names the declaration.

## notes

Where the assertions of the five tests stand, all in `test_declaring_a_budget_gives_no_warning`:

| Today | Case |
| --- | --- |
| `test_no_warning_when_no_budget_declared` | `no budget` |
| `test_wall_seconds_budget_no_longer_warns_after_sprint_199`, `test_declaring_only_wall_seconds_no_longer_warns` | `wall_seconds` |
| `test_event_counts_budget_registers_without_a_warning`, `test_declaring_event_counts_does_not_warn` | `event_counts` |

The old tests passed over a `UserWarning` whose text held neither "Budget" nor "event_counts". The new one fails for any.

`_topology_with_wall_cap` silenced a warning that nothing gives any more. `isinstance(Budget, type)` becomes `is Budget`, which says more.

Each bare `yield` after a `return` or a `raise` makes the function an async generator, which a Producer's body must be.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
