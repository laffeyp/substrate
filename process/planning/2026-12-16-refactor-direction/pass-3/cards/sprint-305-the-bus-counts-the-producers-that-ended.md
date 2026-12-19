---
id: 305
status: pending
phase: 3
pass_kind: functional
---

# Sprint 305 — the open Bus does nothing twice for a message

## scope

`OpenBus` does once what it does again today for each message:

- `ended` gives a number the Bus raises when a Producer ends, and no longer sums three counts at each read.
- A View that raises ends the cycle where it raises, and the Bus no longer asks its phase again after the Views.
- `next_batch` asks the inbox for its size once, not before each message.
- `has_starts` says whether a Producer waits to be started, so the run need not take an empty list to learn it (card 307).

What the Bus records and gives out does not change.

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
- After a View raises, no later View, no Route and no Trigger gets the event, and the run has failed.
- A batch holds every message that waits, in order, and gives back one credit for each `Emission` in it.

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

    @property
    def has_starts(self) -> bool:
        return bool(self._starts)
```

**`src/substrate/bus/open_bus.py`**, lines 133–135. Old:

```python
        batch = [await self._inbox.get()]
        while not self._inbox.empty():
            batch.append(self._inbox.get_nowait())
```

New:

```python
        batch = [await self._inbox.get()]
        for _ in range(self._inbox.qsize()):
            batch.append(self._inbox.get_nowait())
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

**`src/substrate/bus/open_bus.py`**, lines 184–190. Old:

```python
        if event.kind in _ENDED_KINDS:
            self._running = max(0, self._running - 1)
        self._update_views(event)
        if self._phase.is_terminal:
            return
        self._stage_routes(event)
        self._answer_triggers(event)
```

New:

```python
        if event.kind in _ENDED_KINDS:
            self._ended += 1
            self._running = max(0, self._running - 1)
        self._deliver(event)
```

**`src/substrate/bus/open_bus.py`**, lines 204–210. Old:

```python
    def _update_views(self, event: Event) -> None:
        for view in self._view_dispatch.parts_reached_by(event):
            try:
                view.update(event)
            except Exception as exc:  # noqa: BLE001 — a View that raises ends the run, and the last event says which
                self._end_on_view_failure(view, event.seq, exc)
                return
```

New:

```python
    def _deliver(self, event: Event) -> None:
        for view in self._view_dispatch.parts_reached_by(event):
            try:
                view.update(event)
            except Exception as exc:  # noqa: BLE001 — a View that raises ends the run, and the last event says which
                self._end_on_view_failure(view, event.seq, exc)
                return
        self._stage_routes(event)
        self._answer_triggers(event)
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


def test_the_bus_has_starts_until_they_are_taken(record):
    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda context: None),))
    had_starts_at_first = bus.has_starts

    bus.process(Emission(_INSTANCE, Draft(words=3)))
    had_starts_once_fired = bus.has_starts
    bus.take_starts()

    assert (had_starts_at_first, had_starts_once_fired, bus.has_starts) == (False, True, False)
```

### Content assertions

- `sh -c 'test "$(grep -c "sum(counts\[kind\] for kind in _ENDED_KINDS)" src/substrate/bus/open_bus.py)" -eq 1'`
- `sh -c 'test "$(grep -c "is_terminal" src/substrate/bus/open_bus.py)" -eq 1'`
- `grep -q "range(self._inbox.qsize())" src/substrate/bus/open_bus.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/termination tests/topology tests/runtime tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- none new. A Bus restored with two ends in its record and given a third answers 3. A run whose View raises records the event and then `substrate.RunFinalised`, and starts nothing (`test_a_view_that_raises_ends_the_run`).

## rules

- 14: `_run_cycle` appends and `_deliver` gives the event to the parts. The failure leaves where it happens.
- 15: `_run_cycle` is the one place that raises the number of ends and `restore` the one that sets it, both inside the Bus.
- 16: that number can be worked out from the counts, and it was. The exception is for speed, with its measurement below.
- 21: the tests give a Bus messages and read what it answers.

## done criteria

For a message, the Bus reads its phase once, sums nothing and asks the inbox nothing it knows.

## notes

Card 128 put the sum in place of pass 2's counter, on rule 16. `TermContext` carries the number for every event, and the sum takes 0.2 µs of the 0.8 µs `consult` takes. Nothing may be slower than pass 2, so the counter comes back, inside the Bus and set from the record in one line.

Pass 2 left the cycle from the failure itself; the second reading of `is_terminal` takes about 30 ns an event.

The size of the inbox cannot change while `next_batch` empties it, because nothing there awaits. In a batch of 1,000 the new loop takes 103 ns a message with the loop that gives back the credits, against 113 today and 105 in pass 2. A batch of one takes 83 against 167 in pass 2, which met a `QueueEmpty` at the end of each batch.

`termination/terminator.py` needs no change: it reads `ended` as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
