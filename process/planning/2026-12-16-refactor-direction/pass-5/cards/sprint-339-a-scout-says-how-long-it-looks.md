---
id: 339
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 339 — a scout says how long it looks

## scope

`_scout` of `tests/record/record_topologies.py` takes the seconds it looks, not a boolean, and `tests/record/test_inspect.py` imports `error_sentinel` at its top.

## prerequisites

- 1151 (stops the earlier test's follower before the shared record-suite checks)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/record_topologies.py`
- `tests/record/test_inspect.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The committed records keep every frame. They hold the name of the body, `_scout.<locals>.scout`, so both names stay, and a scout that looks for no time does not wait at all.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/record_topologies.py`
- `tests/record/test_inspect.py`

### Edits

**`record_topologies.py`**. Old:

```python
SLOW_SCOUTS = ("delta", "epsilon")
```

New:

```python
SLOW_SCOUTS = ("delta", "epsilon")
LONGER_THAN_THE_RUN_SECONDS = 3600.0
```

Old:

```python
def _scout(name: str, severity: int, slow: bool) -> Producer[None, Finding]:
    async def scout(_: None, /) -> AsyncIterator[Finding]:
        if slow:
            await asyncio.sleep(3600)
```

New:

```python
def _scout(name: str, severity: int, *, looks_for_seconds: float) -> Producer[None, Finding]:
    async def scout(_: None, /) -> AsyncIterator[Finding]:
        if looks_for_seconds > 0:
            await asyncio.sleep(looks_for_seconds)
```

Old:

```python
    fast = tuple(_scout(name, index + 1, False) for index, name in enumerate(FAST_SCOUTS))
    slow = tuple(_scout(name, 5, True) for name in SLOW_SCOUTS)
```

New:

```python
    fast = tuple(
        _scout(name, severity, looks_for_seconds=0)
        for severity, name in enumerate(FAST_SCOUTS, start=1)
    )
    slow = tuple(
        _scout(name, 5, looks_for_seconds=LONGER_THAN_THE_RUN_SECONDS) for name in SLOW_SCOUTS
    )
```

Old:

```python
    async def lingering(_: None, /) -> AsyncIterator[Echoed]:
        await asyncio.sleep(3600)
```

New:

```python
    async def lingering(_: None, /) -> AsyncIterator[Echoed]:
        await asyncio.sleep(LONGER_THAN_THE_RUN_SECONDS)
```

**`test_inspect.py`**. Old:

```python
from substrate.record.projections.divergence import first_divergence
```

New:

```python
from substrate.record.projections.divergence import error_sentinel, first_divergence
```

Old:

```python
from substrate.record.projections.provenance import explain_producer, trace_ancestry, view_at
```

New:

```python
from substrate.record.projections.provenance import (
    decisions_between,
    explain_producer,
    trace_ancestry,
    view_at,
)
```

Old:

```python
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from substrate.record.projections.provenance import decisions_between
```

New:

```python
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
```

Old:

```python
    from substrate.record.projections.divergence import error_sentinel

    assert error_sentinel("ValueError('boom at /tmp/x')") == "<ValueError>"
```

New:

```python
    assert error_sentinel("ValueError('boom at /tmp/x')") == "<ValueError>"
```

### Content assertions

- `sh -c '! grep -n "slow: bool\|sleep(3600)" tests/record/record_topologies.py'`
- `uv run --locked --extra dev --python 3.12 python -c "from tests.record.record_topologies import fan_out_and_cancel as f; assert f().producers[0].body.__qualname__ == '_scout.<locals>.scout'"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/record_topologies.py tests/record/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/record_topologies.py tests/record/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/record_topologies.py tests/record/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 14: no boolean that switches a function between two jobs; a scout looks, for a time that is given.
- 9: imports at the top.

## done criteria

`record_topologies.py` has no boolean argument, and its committed records still match at the close of the pass.

## notes

`await asyncio.sleep(0)` gives the loop a turn and would change the order of the frames, so a scout with nothing to wait for does not call it.

`scripts/diff_regenerated_records.py` compares the committed records with fresh ones, once, at the close (G1).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
