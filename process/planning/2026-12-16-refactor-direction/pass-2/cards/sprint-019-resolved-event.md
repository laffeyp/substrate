---
id: 019
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 019 — a pending message resolves to a ResolvedEvent

## scope

`runtime/payload_resolution.py` gains `ExternalEmission`, `ResolvedEvent` and `resolve_lifecycle`. `resolve_pending` accepts a lifecycle Struct and an `ExternalEmission`, and returns a `ResolvedEvent`. The Bus writes every frame through one method, `write_event`, which `append_event` and `_view_failure` use. `Lifecycle`, `append_envelope` and the dict form of a Producer's identity stay beside the new forms until card 030.

## prerequisites

- 001 (adds `lifecycle_schema`)
- 002 (creates `event/lifecycle.py`)
- 009 (names the types of `encoding.py`)
- 018 (changes `bus/bus.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1, §2, §3, §7
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/bus/bus.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/encoding.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same kind, schema, producer and payload for each message, in the record and in the running topology.
- The writer loop gives back an admission credit for each `Emission` and for nothing else.
- A frame is written, counted and noted as the last in the same order as today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/bus/bus.py`

### Edits

**`src/substrate/runtime/payload_resolution.py`**, the whole file, lines 1–110 as they stand at `2ffa17b3`, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a message the Bus processes becomes an event: its kind, schema, producer and payloads."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct

from ..encoding import SafeCanonical, safe_raw, try_canonical
from ..event import Event, ProducerRef
from ..event.kinds import is_reserved, lifecycle_schema
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration

BLOB_THRESHOLD_BYTES = 64 * 1024


@dataclass(frozen=True)
class Emission:
    producer: ProducerRef
    emitted: object


@dataclass(frozen=True)
class ExternalEmission:
    kind: str
    canonical: SafeCanonical


@dataclass(frozen=True)
class Lifecycle:
    kind: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class ResolvedEvent:
    kind: str
    schema: str
    producer: ProducerRef | None
    recorded_payload: Any
    live_payload: Any

    def recorded_event(self, seq: int, t: float) -> Event:
        return Event(
            seq=seq,
            kind=self.kind,
            schema=self.schema,
            producer=self.producer,
            t=t,
            payload=self.recorded_payload,
        )


def resolve_pending(
    registration: Registration,
    record: RecordWriter,
    pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(registration, record, pending)
    if isinstance(pending, ExternalEmission):
        return _resolve_external(record, pending)
    if isinstance(pending, Lifecycle):
        return _resolve_payload_dict(record, pending)
    return resolve_lifecycle(pending)


def resolve_lifecycle(event: LifecycleEvent) -> ResolvedEvent:
    payload = msgspec.to_builtins(event)
    return ResolvedEvent(
        kind=event.wire_kind,
        schema=lifecycle_schema(event.wire_kind),
        producer=None,
        recorded_payload=payload,
        live_payload=payload,
    )


def _resolve_payload_dict(record: RecordWriter, message: Lifecycle) -> ResolvedEvent:
    if not is_reserved(message.kind):
        canonical = try_canonical(message.payload)
        if canonical.ok:
            return _resolve_external(record, ExternalEmission(message.kind, canonical))
    return ResolvedEvent(
        kind=message.kind,
        schema=lifecycle_schema(message.kind),
        producer=None,
        recorded_payload=message.payload,
        live_payload=message.payload,
    )


def _resolve_external(record: RecordWriter, external: ExternalEmission) -> ResolvedEvent:
    recorded, live = offload_payload(record, external.canonical)
    return ResolvedEvent(
        kind=external.kind,
        schema=lifecycle_schema(external.kind),
        producer=None,
        recorded_payload=recorded,
        live_payload=live,
    )


def _resolve_emission(
    registration: Registration, record: RecordWriter, emission: Emission
) -> ResolvedEvent:
    version = _declared_version(registration, emission)
    if isinstance(version, InvalidReason):
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=version,
                raw_payload=safe_raw(emission.emitted),
                producer=emission.producer,
            ),
        )
    canonical = try_canonical(emission.emitted)
    if canonical.reason is not None:
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=InvalidReason(canonical.reason.value),
                raw_payload=canonical.raw,
                producer=emission.producer,
                at_path=canonical.at_path if canonical.at_path is not None else UNSET,
            ),
        )
    kind = type(emission.emitted).__name__
    recorded, live = offload_payload(record, canonical)
    return ResolvedEvent(
        kind=kind,
        schema=f"{kind}@{version}",
        producer=emission.producer,
        recorded_payload=recorded,
        live_payload=live,
    )


def _declared_version(registration: Registration, emission: Emission) -> int | InvalidReason:
    emitted = emission.emitted
    kind = type(emitted).__name__
    declared = registration.producer_kinds.get(emission.producer.kind)
    if declared is None or not isinstance(emitted, Struct) or is_reserved(kind):
        return InvalidReason.UNKNOWN_KIND
    if kind not in declared.schemas:
        return InvalidReason.UNKNOWN_KIND
    schema, version = declared.schemas[kind]
    return version if isinstance(emitted, schema) else InvalidReason.SCHEMA_VIOLATION


def _resolve_invalid(record: RecordWriter, invalid: ProducerEmittedInvalidEvent) -> ResolvedEvent:
    resolved = resolve_lifecycle(invalid)
    canonical = try_canonical(resolved.live_payload)
    if not canonical.ok:
        return resolved
    recorded, _ = offload_payload(record, canonical)
    return replace(resolved, recorded_payload=recorded)


def offload_payload(record: RecordWriter, sc: SafeCanonical) -> tuple[Any, Any]:
    if sc.nbytes <= BLOB_THRESHOLD_BYTES:
        return sc.builtins, sc.builtins
    blob_reference = record.put_blob(sc.raw_bytes)
    return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}, sc.builtins
```

**`src/substrate/bus/bus.py`**, the imports, lines 17–29 as card 018 leaves them. Old:

```python
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
)
from ..record.sidecar import DiagnosticSidecar
from ..runtime.lifecycle_events import RunFailureReason
from ..runtime.payload_resolution import Emission, Lifecycle, resolve_pending
```

New:

```python
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import LifecycleEvent, RunFailureReason, RunFinalised
from ..record.sidecar import DiagnosticSidecar
from ..runtime.payload_resolution import (
    Emission,
    ExternalEmission,
    Lifecycle,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
```

**`src/substrate/bus/bus.py`**, `submit_emission`. Old:

```python
    async def submit_emission(self, ref: dict[str, Any], obj: Any) -> None:
        if self.in_cycle:
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self.credits.acquire()
        self.inbox.put_nowait(Emission(ref, obj))
```

New:

```python
    async def submit_emission(
        self, producer: ProducerRef | dict[str, Any], emitted: object
    ) -> None:
        if self.in_cycle:
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self.credits.acquire()
        if isinstance(producer, dict):
            producer = ProducerRef(**producer)
        self.inbox.put_nowait(Emission(producer, emitted))
```

**`src/substrate/bus/bus.py`**, the start of `process_event`. Old:

```python
    def process_event(self, pending: Emission | Lifecycle) -> None:
        if self._runtime._phase.is_terminal:
            return
        self.in_cycle = True
        try:
            kind, schema, env_producer, disk_payload, memory_payload = resolve_pending(
                self._reg, self._record, pending
            )
            event = self.append_event(kind, schema, env_producer, disk_payload, memory_payload)
            self._track_lifecycle(event)
```

New:

```python
    def process_event(
        self, pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle
    ) -> None:
        if self._runtime._phase.is_terminal:
            return
        self.in_cycle = True
        try:
            event = self.append_event(resolve_pending(self._reg, self._record, pending))
            self._track_lifecycle(event)
```

**`src/substrate/bus/bus.py`**, `append_envelope` and `append_event` as card 018 leaves them. Old:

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
        self._runtime._last_event = event
        self._runtime._final_event = event
        return event
```

New:

```python
    def append_envelope(
        self,
        kind: str,
        schema: str,
        producer: ProducerRef | None,
        payload: dict[str, Any],
    ) -> Event:
        return self.write_event(ResolvedEvent(kind, schema, producer, payload, payload))

    def write_event(self, resolved: ResolvedEvent) -> Event:
        event = resolved.recorded_event(self.next_seq, time.time())
        self._record.append(event)
        self.next_seq = event.seq + 1
        return event

    def append_event(self, resolved: ResolvedEvent) -> Event:
        event = msgspec.structs.replace(self.write_event(resolved), payload=resolved.live_payload)
        self.counts[event.kind] = self.counts.get(event.kind, 0) + 1
        self._runtime._last_event = event
        self._runtime._final_event = event
        return event
```

**`src/substrate/bus/bus.py`**, `_view_failure` as card 018 leaves it. Old:

```python
    def _view_failure(self, view_name: str, seq: int, exc: Exception) -> None:
        rt = self._runtime
        payload = {
            "reason": RunFailureReason.VIEW_FAILURE,
            "view": view_name,
            "seq": seq,
            "error": describe_error(exc),
        }
        schema = f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}"
        rt._final_event = self.append_envelope(RUN_FINALISED, schema, None, payload)
        rt._last_event = rt._final_event
        self.counts[RUN_FINALISED] = self.counts.get(RUN_FINALISED, 0) + 1
        self.control.clear()
        rt._phase = RunPhase.FAILED
```

New:

```python
    def _view_failure(self, view_name: str, seq: int, exc: Exception) -> None:
        finalised = RunFinalised(
            reason=RunFailureReason.VIEW_FAILURE,
            view=view_name,
            seq=seq,
            error=describe_error(exc),
        )
        self.append_event(resolve_lifecycle(finalised))
        self.control.clear()
        self._runtime._phase = RunPhase.FAILED
```

### Content assertions

- `sh -c 'test "$(grep -c "self._record.append(" src/substrate/bus/bus.py)" = 1'`
- `sh -c '! grep -n "LIFECYCLE_SCHEMA_VERSION\|type: ignore" src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record tests/conformance/test_conformance.py tests/producer` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: one method writes a frame, `def write_event(self, resolved: ResolvedEvent) -> Event:`.
- 12: the Event that goes to the record is built in one place, `def recorded_event(self, seq: int, t: float) -> Event:`, for the Bus and for `append_at_rest`.
- 14: each kind of message has its own function, and `resolve_pending` only chooses; a bad case returns first, `if not canonical.ok: return resolved`.
- 16: the five values that were a tuple are a type, `class ResolvedEvent`; the choice of why an emission is refused is an enum, `InvalidReason.SCHEMA_VIOLATION`.
- 17: the two payloads are named for what they are, `recorded_payload` and `live_payload`.

## done criteria

`resolve_pending` returns a `ResolvedEvent` and takes every form of message, and one place in the Bus appends to the record.

## notes

What `_declared_version` returns follows the old tests in their order: no registered Producer, not a Struct, or a reserved name gives `UNKNOWN_KIND`; a kind the Producer does not declare gives `UNKNOWN_KIND`; a declared name on another class gives `SCHEMA_VIOLATION`; otherwise the declared version. `canonical.reason` is `None` exactly when `canonical.ok` is true, and testing it lets `mypy` see that the reason is there. `InvalidReason(canonical.reason.value)` works with the reason `encoding.py` gives now and with the `EncodingFailure` card 033 puts there.

`resolve_lifecycle` is public because `RunTerminator` (card 021) and `append_at_rest` (card 020) write lifecycle events outside the append cycle. A lifecycle payload in a running topology is the plain form of its Struct, a dict; a failure reason that was a `StrEnum` member in it is now the equal string.

`_view_failure` goes through `append_event`, which sets `_last_event` and `_final_event` and counts the event, as the old lines did by hand.

`submit_emission` takes the new and the old form of a Producer's identity until card 027 moves the supervisor. `_resolve_payload_dict` keeps the two things a `Lifecycle` carries today: a reserved kind's dict goes in as it is, and an outside event's payload is made canonical again and may go to the blob store. Card 030 takes both out, with `append_envelope`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
