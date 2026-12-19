---
id: 347
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 347 — started and ended instances are counted in place

## scope

The fold of `started_completed_counts` adds one to the count it is given. Today it copies a whole count at each start and end of a Producer. The View's value is a copy, so a value already read does not change with later events.

## prerequisites

- 332 (changes `view/standard.py`)
- 337 (changes `tests/view/test_standard.py`)

## where this card stands in the order

After card 337 and before card 338, which installs substrate into substrate-ui.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/standard.py`
- `src/substrate/view/view.py`
- `tests/view/test_standard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The value is an `InstanceCounts` of two `Counter`s, with the same counts as before, under a run and under `view_at`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/standard.py`
- `tests/view/test_standard.py`

### Edits

**`src/substrate/view/standard.py`**, line 8. Old:

```python
from dataclasses import dataclass, field, replace
```

New:

```python
from dataclasses import dataclass, field
```

**`src/substrate/view/standard.py`**, lines 136–140, as card 332 leaves them. Old:

```python
def _count_instance(counts: InstanceCounts, event: Event) -> InstanceCounts:
    instance = Counter([msgspec.to_builtins(event.payload)["producer"]["kind"]])
    if event.kind == PRODUCER_STARTED:
        return replace(counts, started=counts.started + instance)
    return replace(counts, ended=counts.ended + instance)
```

New:

```python
def _count_instance(counts: InstanceCounts, event: Event) -> InstanceCounts:
    payload = event.payload
    built = payload if isinstance(payload, dict) else msgspec.to_builtins(payload)
    counted = counts.started if event.kind == PRODUCER_STARTED else counts.ended
    counted[built["producer"]["kind"]] += 1
    return counts
```

**`src/substrate/view/standard.py`**, lines 190–197, as card 332 leaves them. Old:

```python
def started_completed_counts(name: StrEnum | None = None) -> View[InstanceCounts]:
    return View(
        _view_name("started-completed-counts", name),
        InstanceCounts,
        lambda counts: counts,
        on=(ProducerStarted, ProducerCompleted, ProducerFailed, ProducerCancelled),
        fold=_count_instance,
    )
```

New:

```python
def started_completed_counts(name: StrEnum | None = None) -> View[InstanceCounts]:
    return View(
        _view_name("started-completed-counts", name),
        InstanceCounts,
        lambda counts: InstanceCounts(counts.started.copy(), counts.ended.copy()),
        on=(ProducerStarted, ProducerCompleted, ProducerFailed, ProducerCancelled),
        fold=_count_instance,
    )
```

**`tests/view/test_standard.py`**, lines 102–103. Old:

```python
    assert counts.started == {"scout": 2, "judge": 1}
    assert counts.ended == {"scout": 1, "judge": 1}
```

New:

```python
    assert counts.started == {"scout": 2, "judge": 1}
    assert counts.ended == {"scout": 1, "judge": 1}


def test_counts_already_read_do_not_change_with_later_events():
    view = started_completed_counts()
    start = _event(ProducerStarted(producer=ProducerRef(kind="scout", instance="01S")))
    view.update(start)
    read = view.value()

    view.update(start)

    assert read.started == {"scout": 1}
    assert view.value().started == {"scout": 2}
```

### Content assertions

- `sh -c '! grep -nw replace src/substrate/view/standard.py'`
- `grep -q "def test_counts_already_read_do_not_change_with_later_events" tests/view/test_standard.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/standard.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/standard.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/record/test_inspect.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 12: the fold changes what it is given, as `_append_payload` does in the same file.
- 15: the count belongs to the View, and what a reader is given is its own.
- 21: the new test reads the View, folds once more and reads again.

## done criteria

A start or an end of a Producer costs the same however many kinds have been counted.

## notes

Card 071 gives the reason a fold may change the state it is given: `for_new_run()` makes each run its own.

The payload is a dict in a run and a lifecycle Struct under `view_at`. The fold asks which, because `to_builtins` on a dict that needs no change costs as much as the rest of the fold.

Timed alone on one machine:

| | Today | This card | `StartedCompletedCounts`, the form of pass 2 |
| --- | --- | --- | --- |
| one event, 1 kind counted | 1,006 ns | 86 ns | 73 ns |
| one event, 20 kinds counted | 2,512 ns | 85 ns | 72 ns |
| one read, 20 kinds counted | no copy | 679 ns | 108 ns |

The last 13 ns of an event are the `Counter`, whose count starts at zero without being told. The old form also copied at each read; a copy of a `Counter` costs more than that of a dict. `docs/api.md` states the value as two `Counter`s, so the type stays. No Topology of either repository uses this View today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
