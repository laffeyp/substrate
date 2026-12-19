---
id: 301
status: pending
phase: 3
pass_kind: functional
---

# Sprint 301 — Dispatch reads the positions it stored when it was built

## scope

`Dispatch.parts_reached_by` takes the stored positions of the event's kind as they are. It joins and sorts positions only when a part listens to the event's Producer. Today it fills and sorts a set for every event, three times an event. The parts it returns and their order do not change.

## prerequisites

- 122 (creates `bus/dispatch.py` and its test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/bus/dispatch.py`
- `tests/bus/test_dispatch.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An event reaches each part that listens to its kind, its Producer's kind or its Producer's instance once, in declared order.
- The list returned is the caller's own; changing it does not change the tables.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus/dispatch.py`

### Edits

**`src/substrate/bus/dispatch.py`**, line 8. Old:

```python
from collections.abc import Callable, Iterable
```

New:

```python
from collections.abc import Callable, Iterable, Sequence
```

**`src/substrate/bus/dispatch.py`**, lines 41–46. Old:

```python
    def parts_reached_by(self, event: Event) -> list[Part]:
        reached = set(self._by_kind.get(event.kind, ()))
        if event.producer is not None:
            reached.update(self._by_producer.get(event.producer.kind, ()))
            reached.update(self._by_producer.get(event.producer.instance, ()))
        return [self._parts[position] for position in sorted(reached)]
```

New:

```python
    def parts_reached_by(self, event: Event) -> list[Part]:
        positions: Sequence[int] = self._by_kind.get(event.kind, ())
        producer = event.producer
        if producer is not None and self._by_producer:
            by_producer = (
                *self._by_producer.get(producer.kind, ()),
                *self._by_producer.get(producer.instance, ()),
            )
            if by_producer:
                positions = sorted({*positions, *by_producer})
        return [self._parts[position] for position in positions]
```

### Content assertions

- `sh -c 'test "$(grep -c "sorted(" src/substrate/bus/dispatch.py)" -eq 1'`
- `sh -c '! grep -n "reached.update" src/substrate/bus/dispatch.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/dispatch.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/dispatch.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- none new. `tests/bus/test_dispatch.py` gives ten events to seven parts and compares the names reached with the declared order: by kind, by Producer, by both, and by neither.

## rules

- 12: the card uses the tables `_positions` already builds.
- 16: a position is stored once for each name; no second table of parts is kept.
- 18: the tables are built once, when the Bus is opened, and a lookup only reads them.

## done criteria

For an event no part follows by Producer, a lookup is one dict get and the list of the parts found.

## notes

Technical spec §6.5: the index is "Built once at registration freeze, immutable for the run", and a lookup is "two dict gets plus iteration over actual matches". `_positions` fills its lists in declared order, so the positions of one kind are sorted already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
