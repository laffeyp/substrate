---
id: 018
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 018 — the Bus appends an Event

## scope

`Bus.append_envelope` builds an `Event`, appends it to the record and returns it. `append_event` and `_view_failure` take the Event from it and no longer build a second one by hand. `tests/record/test_record_integrity.py` reads the Event the writer is given, and frames an Event.

## prerequisites

- 011 (changes `tests/record/test_record_integrity.py`)
- 013 (lets `RecordWriter.append` take an Event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and §2
- `src/substrate/bus/bus.py`
- `src/substrate/event/event.py`
- `src/substrate/record/record_writer.py`
- `tests/record/test_record_integrity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same frames. A failed append consumes no seq.
- A View still receives the full payload when the record holds a blob reference.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus/bus.py`
- `tests/record/test_record_integrity.py`

### Edits

**`src/substrate/bus/bus.py`**, lines 11–14. Old:

```python
from typing import TYPE_CHECKING, Any

from ..encoding import content_hash
from ..event import Event, ProducerRef, build_envelope
```

New:

```python
from typing import TYPE_CHECKING, Any

import msgspec

from ..encoding import content_hash
from ..event import Event, ProducerRef
```

**`src/substrate/bus/bus.py`**, lines 182–215 before the edit above. Old:

```python
    def append_envelope(
        self,
        kind: str,
        schema: str,
        producer: dict[str, Any] | None,
        payload: Any,
    ) -> dict[str, Any]:
        seq = self.next_seq
        envelope = build_envelope(seq, kind, schema, producer, time.time(), payload)
        self._record.append(envelope)
        self.next_seq = seq + 1
        return envelope

    def append_event(
        self,
        kind: str,
        schema: str,
        env_producer: dict[str, Any] | None,
        disk_payload: Any,
        memory_payload: Any,
    ) -> Event:
        envelope = self.append_envelope(kind, schema, env_producer, disk_payload)
        event = Event(
            seq=envelope["seq"],
            kind=kind,
            schema=schema,
            producer=ProducerRef(**env_producer) if env_producer else None,
            t=envelope["t"],
            payload=memory_payload,
        )
        self.counts[kind] = self.counts.get(kind, 0) + 1
```

New:

```python
    def append_envelope(
        self,
        kind: str,
        schema: str,
        producer: dict[str, Any] | None,
        payload: object,
    ) -> Event:
        event = Event(
            seq=self.next_seq,
            kind=kind,
            schema=schema,
            producer=ProducerRef(**producer) if producer else None,
            t=time.time(),
            payload=payload,
        )
        self._record.append(event)
        self.next_seq = event.seq + 1
        return event

    def append_event(
        self,
        kind: str,
        schema: str,
        env_producer: dict[str, Any] | None,
        disk_payload: object,
        memory_payload: object,
    ) -> Event:
        appended = self.append_envelope(kind, schema, env_producer, disk_payload)
        event = msgspec.structs.replace(appended, payload=memory_payload)
        self.counts[kind] = self.counts.get(kind, 0) + 1
```

**`src/substrate/bus/bus.py`**, lines 236–246 before the edits above. Old:

```python
        schema = f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}"
        envelope = self.append_envelope(RUN_FINALISED, schema, None, payload)
        rt._final_event = Event(
            seq=envelope["seq"],
            kind=RUN_FINALISED,
            schema=schema,
            producer=None,
            t=envelope["t"],
            payload=payload,
        )
        rt._last_event = rt._final_event
```

New:

```python
        schema = f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}"
        rt._final_event = self.append_envelope(RUN_FINALISED, schema, None, payload)
        rt._last_event = rt._final_event
```

**`tests/record/test_record_integrity.py`**, line 14. Old:

```python
from substrate.event.kinds import (
```

New:

```python
from substrate.event import Event
from substrate.event.kinds import (
```

**`tests/record/test_record_integrity.py`**, lines 91–95 of the file at `2ffa17b3`. Old:

```python
    def append_once_fails(self: RecordWriter, envelope: dict) -> None:
        if envelope["kind"] == "Note" and not state["failed"]:
            state["failed"] = True
            raise FrameTooLargeError("planted")
        real_append(self, envelope)
```

New:

```python
    def append_once_fails(self: RecordWriter, event: Event) -> None:
        if event.kind == "Note" and not state["failed"]:
            state["failed"] = True
            raise FrameTooLargeError("planted")
        real_append(self, event)
```

**`tests/record/test_record_integrity.py`**, lines 155–157 of the file at `2ffa17b3`, in `test_a_frame_holding_nan_is_cut_not_a_crash`. Old:

```python
    good = framing.frame(
        {"seq": 0, "kind": "X", "payload": {}, "producer": None, "schema": "X@1", "t": 0.0}
    )
```

New:

```python
    good = framing.frame(Event(seq=0, kind="X", schema="X@1", producer=None, t=0.0, payload={}))
```

### Content assertions

- `sh -c '! grep -n "build_envelope\|envelope\[" src/substrate/bus/bus.py tests/record/test_record_integrity.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: msgspec copies the Event with its other payload, `msgspec.structs.replace(appended, payload=memory_payload)`.
- 16: an appended event has one form; the seq and the time are read from it, not from a dict beside it.
- 19: the seq moves on only after the append returns, `self.next_seq = event.seq + 1`.

## done criteria

The Bus gives the record writer an Event and builds no envelope dict.

## notes

The producer goes to disk as a `ProducerRef`, whose plain form is `{"kind", "instance", "parent"}` with `parent` written when it is `null`, the three keys of the dict it was. `RunTerminator` calls `append_envelope` twice and reads no result, so the new return type does not touch it. Card 019 rewrites these methods around `ResolvedEvent`; this card stands alone so that it and the test that patches the writer change together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
