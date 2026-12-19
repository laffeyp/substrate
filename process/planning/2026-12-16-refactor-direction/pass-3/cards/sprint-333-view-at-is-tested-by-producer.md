---
id: 333
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 333 — `view_at` is tested with a View that listens to a Producer

## scope

`tests/record/test_inspect.py` gains a test that `view_at` folds the events a Producer emitted. `tests/runtime/test_runtime_liveness.py` loses `test_one_subscription_rule`, which tests a method of the class card 345 removes and that nothing calls after card 332.

## prerequisites

- 332 (`view_at` uses `Dispatch`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_inspect.py`
- `tests/runtime/test_runtime_liveness.py`
- `tests/bus/test_dispatch.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each case of the removed test is tested elsewhere; the notes say where.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_inspect.py`
- `tests/runtime/test_runtime_liveness.py`

### Edits

**`tests/record/test_inspect.py`**, line 19. Old:

```python
from substrate.view.standard import KindCount, kind_count
```

New:

```python
from substrate.view.standard import KindCount, kind_count, producer_buffer
```

**`tests/record/test_inspect.py`**, lines 152–154. Old:

```python
    answers = [view_at(tmp_path / "run", last, counts) for _ in range(2)]

    assert answers == [3, 3]
```

New:

```python
    answers = [view_at(tmp_path / "run", last, counts) for _ in range(2)]

    assert answers == [3, 3]


async def test_view_at_folds_every_event_a_producer_emitted(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    emitted = view_at(tmp_path / "run", last, producer_buffer(_doubler))

    assert {event.original for event in emitted} == {1, 2, 3}
```

**`tests/runtime/test_runtime_liveness.py`**, line 3. Old:

```python
"""Tests cancellation, event-count caps, factory refusal, subscription matching and run outcomes."""
```

New:

```python
"""Tests cancellation, event-count caps, factory refusal and run outcomes."""
```

**`tests/runtime/test_runtime_liveness.py`**, line 16, removed. Old:

```python
from substrate.event import Event, ProducerRef, Subscription
```

**`tests/runtime/test_runtime_liveness.py`**, lines 127–138. Old:

```python
def test_one_subscription_rule() -> None:
    ref = ProducerRef(kind="writer", instance="i-1", parent=None)
    event = Event(seq=0, kind="Note", schema="Note@1", producer=ref, t=0.0, payload={})
    assert Subscription(kinds=frozenset({"Note"})).matches(event)
    assert Subscription(producers=frozenset({"writer"})).matches(event)
    assert Subscription(producers=frozenset({"i-1"})).matches(event)
    assert not Subscription(kinds=frozenset({"Other"})).matches(event)
    bare = Event(seq=1, kind="Note", schema="Note@1", producer=None, t=0.0, payload={})
    assert not Subscription(producers=frozenset({"writer"})).matches(bare)


def test_one_copy_of_the_outcome_strings() -> None:
```

New:

```python
def test_one_copy_of_the_outcome_strings() -> None:
```

### Content assertions

- `grep -q "def test_view_at_folds_every_event_a_producer_emitted" tests/record/test_inspect.py`
- `sh -c '! grep -niw subscription tests/runtime/test_runtime_liveness.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_inspect.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_inspect.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/runtime/test_runtime_liveness.py tests/bus/test_dispatch.py` returns 0

## observation contract

None beyond the tests.

## rules

- 12: the new test uses the module's own Topology and `producer_buffer`.
- 21: it runs a Topology, asks one question of its record, and checks the answer.

## done criteria

The rule for what an event reaches is tested once for `Dispatch`, and once through `view_at` by kind and by Producer.

## notes

One test is removed, `test_one_subscription_rule`. The ground is the plan's row for pass 3, "`Subscription` … Removed": the test cannot outlive the class, which card 345 removes. Each of its cases is still tested in `tests/bus/test_dispatch.py`, in the table of `test_an_event_reaches_each_part_that_listens_once_in_declared_order`:

| Case of the removed test | Place |
| --- | --- |
| the event's kind is listed | `_event("Alpha")` reaches `alpha` |
| its Producer's kind is listed | `_event("Beta", _WORKER)` reaches `worker` |
| its Producer's instance is listed | `_event("Gamma", _NAMED_IDLE)` reaches `instance` |
| another kind is listed | `_event("Gamma")` does not reach `alpha` |
| the event has no Producer | `_event("Alpha")` does not reach `worker` |

The set in the new test allows any order, because the three instances of `doubler` run at once.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
