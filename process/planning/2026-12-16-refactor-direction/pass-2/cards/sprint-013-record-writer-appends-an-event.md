---
id: 013
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 013 — the record writer appends an Event

## scope

`RecordWriter.append` takes an `Event` and reads its `seq`. Until card 031 its signature accepts the envelope dict beside it. `tests/record/test_record_writer.py` appends Events.

## prerequisites

- 012 (lets `frame` take an Event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `src/substrate/record/record_writer.py`
- `src/substrate/record/framing.py`
- `tests/record/test_record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same bytes, segment bounds and flushes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_writer.py`
- `tests/record/test_record_writer.py`

### Edits

**`src/substrate/record/record_writer.py`**, line 15. Old:

```python
from ..event import BlobRef
```

New:

```python
from ..event import BlobRef, Event
```

**`src/substrate/record/record_writer.py`**, lines 110–121. Old:

```python
    def append(self, envelope: dict[str, Any]) -> None:
        line = framing.frame(envelope)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        seq = envelope.get("seq")
        if isinstance(seq, int):
            if self._first_seq is None:
                self._first_seq = seq
            self._last_seq = seq
        self._maybe_fsync()
        if self._seg_bytes > SEGMENT_MAX_BYTES:
            self._seal_and_roll()
```

New:

```python
    def append(self, event: Event | dict[str, Any]) -> None:
        line = framing.frame(event)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        seq = event.seq if isinstance(event, Event) else int(event["seq"])
        if self._first_seq is None:
            self._first_seq = seq
        self._last_seq = seq
        self._maybe_fsync()
        if self._seg_bytes > SEGMENT_MAX_BYTES:
            self._seal_and_roll()
```

**`tests/record/test_record_writer.py`**, lines 7–21. Old:

```python
import substrate.record.record_writer as record
from substrate.exceptions import RecordGapError
from substrate.record.record_reader import read_record, recover_open_segment
from substrate.record.record_writer import Always, RecordWriter


def _env(seq, kind="K"):
    return {
        "seq": seq,
        "kind": kind,
        "schema": f"{kind}@1",
        "producer": None,
        "t": float(seq),
        "payload": {"n": seq},
    }
```

New:

```python
import substrate.record.record_writer as record
from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record.record_reader import read_record, recover_open_segment
from substrate.record.record_writer import Always, RecordWriter


def _event(seq):
    return Event(seq=seq, kind="K", schema="K@1", producer=None, t=float(seq), payload={"n": seq})
```

**`tests/record/test_record_writer.py`**, lines 27, 39, 51, 60, 79 and 92 before the edit above. Each is the line, old:

```python
        w.append(_env(i))
```

New:

```python
        w.append(_event(i))
```

### Content assertions

- `sh -c '! grep -n "_env(" tests/record/test_record_writer.py'`
- `sh -c 'test "$(grep -c "w.append(_event(i))" tests/record/test_record_writer.py)" = 6'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_writer.py tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_writer.py tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the writer trusts the Event's type; the test for a missing `seq` is gone, `event.seq`.
- 21: the tests append what the Bus appends, `w.append(_event(i))`.

## done criteria

`append` takes an Event, and the writer's tests give it one.

## notes

Every caller passes a `seq`: `bus/bus.py:191`, `runtime/external_event.py:147` and the tests. The test's helper took a `kind` that no call passed, so the parameter is gone (rule 11).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
