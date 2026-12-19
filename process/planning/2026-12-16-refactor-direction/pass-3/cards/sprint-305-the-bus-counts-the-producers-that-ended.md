---
id: 305
status: pending
phase: 3
pass_kind: functional
---

# Sprint 305 — the Bus counts the Producers that ended as they end

## scope

`OpenBus.ended` gives a number the Bus raises when a Producer ends. Today it sums three counts each time it is read, which is once for every event. A test holds that a restored Bus goes on from the ends in its record.

## prerequisites

- 128 (creates `bus/open_bus.py` and its test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/bus/open_bus.py`
- `src/substrate/termination/terminator.py`, `consult`, which reads `ended` for every event
- `tests/bus/test_open_bus.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ended` is the number of `substrate.ProducerCompleted`, `substrate.ProducerFailed` and `substrate.ProducerCancelled` events counted in the run, those before a resumption included.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus/open_bus.py`
- `tests/bus/test_open_bus.py`

### Edits

**`src/substrate/bus/open_bus.py`**, line 47. Old:

```python
_ENDED_KINDS = (PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED)
```

New:

```python
_ENDED_KINDS = frozenset({PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED})
```

**`src/substrate/bus/open_bus.py`**, lines 79–80. Old:

```python
        self._running = 0
        self._is_in_cycle = False
```

New:

```python
        self._running = 0
        self._ended = 0
        self._is_in_cycle = False
```

**`src/substrate/bus/open_bus.py`**, lines 100–102. Old:

```python
    @property
    def ended(self) -> int:
        return sum(self._counts[kind] for kind in _ENDED_KINDS)
```

New:

```python
    @property
    def ended(self) -> int:
        return self._ended
```

**`src/substrate/bus/open_bus.py`**, line 151. Old:

```python
        self._counts = counts
```

New:

```python
        self._counts = counts
        self._ended = sum(counts[kind] for kind in _ENDED_KINDS)
```

**`src/substrate/bus/open_bus.py`**, lines 184–185. Old:

```python
        if event.kind in _ENDED_KINDS:
            self._running = max(0, self._running - 1)
```

New:

```python
        if event.kind in _ENDED_KINDS:
            self._ended += 1
            self._running = max(0, self._running - 1)
```

**`tests/bus/test_open_bus.py`**, lines 18–19. Old:

```python
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
```

New:

```python
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
```

**`tests/bus/test_open_bus.py`**, after the last line of the file. Old:

```python
    assert bus.last_event is not None
    assert bus.last_event.seq == 8
```

New:

```python
    assert bus.last_event is not None
    assert bus.last_event.seq == 8


def test_a_restored_bus_goes_on_counting_the_producers_that_ended(record):
    bus = _open(record)

    bus.restore([], Counter({PRODUCER_STARTED: 3, PRODUCER_COMPLETED: 1, PRODUCER_FAILED: 1}))
    bus.process(ProducerCompleted(producer=_INSTANCE))

    assert (bus.started, bus.ended) == (3, 3)
```

### Content assertions

- `sh -c 'test "$(grep -c "sum(counts\[kind\] for kind in _ENDED_KINDS)" src/substrate/bus/open_bus.py)" -eq 1'`
- `grep -q "self._ended += 1" src/substrate/bus/open_bus.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/termination tests/topology tests/runtime tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- none new. A Bus restored with two ends in its record and given a third answers 3.

## rules

- 15: `_run_cycle` is the one place that raises the number and `restore` the one that sets it, both inside the Bus.
- 16: the number can be worked out from the counts, and it was. The exception is for speed, with its measurement below.
- 21: the test restores a Bus and reads what it answers.

## done criteria

Reading `ended` sums nothing.

## notes

Card 128 put the sum in place of pass 2's counter, on rule 16. `TermContext` carries the number for every event, and the sum takes 0.2 µs of the 0.8 µs `consult` takes. Nothing may be slower than pass 2, so the counter comes back, inside the Bus and set from the record in one line.

`termination/terminator.py` needs no change: it reads `ended` as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
