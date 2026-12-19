---
id: 127
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 127 — the Bus resolves what it is given against the Producers

## scope

`bus/resolution.py` is created. It turns an emission, an outside event or a lifecycle event into what the Bus writes, as `runtime/payload_resolution.py` does, and checks an emission against the `emits` of the Producer that made it, not against a `Registration`. `tests/bus/test_resolution.py` covers the check. The old module stays until nothing uses it.

## prerequisites

- 006 (adds `RecordWriter.offload`)
- 007 (leaves `runtime/payload_resolution.py` as it is read here)
- 061 (creates `producer/producer.py`)
- 126 (adds a line to the form's tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Emission`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/encoding.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/producer/producer.py`

## signal contract

### Emits

- none — no run uses the new module until card 134

### Consumes

- the files under `context_files`

### Invariants

- The reasons of `ProducerEmittedInvalidEvent` stay: an undeclared kind is `unknown_kind`, another type under a declared name is `schema_violation`, a value with no canonical form is `non_canonical_value`.
- The recorded schema is `<kind>@<schema_version>`.

## artifact contract

### Files created

- `src/substrate/bus/resolution.py`
- `tests/bus/test_resolution.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/bus/resolution.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a message the Bus is given becomes an event: its kind, schema, Producer and payloads."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct

from ..encoding import SafeCanonical, safe_raw, try_canonical
from ..event import Event, ProducerRef
from ..event.kinds import is_reserved, lifecycle_schema
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class Emission:
    producer: ProducerRef
    emitted: object


@dataclass(frozen=True)
class ExternalEmission:
    kind: str
    canonical: SafeCanonical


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


def resolve(
    producers: Mapping[str, Producer[Any, Any]],
    record: RecordWriter,
    pending: Emission | ExternalEmission | LifecycleEvent,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(producers, record, pending)
    if isinstance(pending, ExternalEmission):
        return resolve_external(record, pending)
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


def resolve_external(record: RecordWriter, external: ExternalEmission) -> ResolvedEvent:
    return ResolvedEvent(
        kind=external.kind,
        schema=lifecycle_schema(external.kind),
        producer=None,
        recorded_payload=_recorded_payload(record, external.canonical),
        live_payload=external.canonical.builtins,
    )


def _resolve_emission(
    producers: Mapping[str, Producer[Any, Any]], record: RecordWriter, emission: Emission
) -> ResolvedEvent:
    emitted = emission.emitted
    version = _declared_version(producers.get(emission.producer.kind), emitted)
    if isinstance(version, InvalidReason):
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=version, raw_payload=safe_raw(emitted), producer=emission.producer
            ),
        )
    canonical = try_canonical(emitted)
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
    kind = type(emitted).__name__
    return ResolvedEvent(
        kind=kind,
        schema=f"{kind}@{version}",
        producer=emission.producer,
        recorded_payload=_recorded_payload(record, canonical),
        live_payload=canonical.builtins,
    )


def _declared_version(producer: Producer[Any, Any] | None, emitted: object) -> int | InvalidReason:
    kind = type(emitted).__name__
    if producer is None or not isinstance(emitted, Struct) or is_reserved(kind):
        return InvalidReason.UNKNOWN_KIND
    declared = {event_type.__name__: event_type for event_type in producer.emits}.get(kind)
    if declared is None:
        return InvalidReason.UNKNOWN_KIND
    return (
        producer.schema_version if isinstance(emitted, declared) else InvalidReason.SCHEMA_VIOLATION
    )


def _resolve_invalid(record: RecordWriter, invalid: ProducerEmittedInvalidEvent) -> ResolvedEvent:
    resolved = resolve_lifecycle(invalid)
    canonical = try_canonical(resolved.live_payload)
    if not canonical.ok:
        return resolved
    return replace(resolved, recorded_payload=_recorded_payload(record, canonical))


def _recorded_payload(record: RecordWriter, canonical: SafeCanonical) -> object:
    stub = record.offload(canonical)
    return canonical.builtins if stub is None else stub
```

**`tests/bus/test_resolution.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the Bus resolves what a Producer emitted against what the Producer declared."""

import msgspec
import pytest
from msgspec import Struct

from substrate.bus.resolution import Emission, resolve
from substrate.event import ProducerRef
from substrate.event.kinds import PRODUCER_EMITTED_INVALID
from substrate.producer.producer import Producer
from substrate.record.record_reader import resolve_blob_payload
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, RecordWriter


class Draft(Struct, frozen=True):
    text: object


class Stray(Struct, frozen=True):
    text: str


async def writer(_input):
    yield Draft(text="a")


_PRODUCERS = {"writer": Producer(writer, (Draft,), schema_version=4)}
_WRITER = ProducerRef(kind="writer", instance="01W")


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def test_a_declared_event_is_recorded_under_its_kind_and_schema_version(record):
    resolved = resolve(_PRODUCERS, record, Emission(_WRITER, Draft(text="a")))

    assert (resolved.kind, resolved.schema) == ("Draft", "Draft@4")
    assert resolved.producer == _WRITER
    assert resolved.recorded_payload == resolved.live_payload == {"text": "a"}


def test_a_large_event_is_recorded_as_a_blob_and_stays_whole_in_the_run(record, tmp_path):
    text = "x" * BLOB_THRESHOLD_BYTES

    resolved = resolve(_PRODUCERS, record, Emission(_WRITER, Draft(text=text)))

    assert resolved.live_payload == {"text": text}
    assert resolve_blob_payload(resolved.recorded_payload, tmp_path) == {"text": text}


@pytest.mark.parametrize(
    ("producer", "emitted", "reason"),
    [
        (_WRITER, Stray(text="a"), "unknown_kind"),
        (_WRITER, {"text": "a"}, "unknown_kind"),
        (ProducerRef(kind="reader", instance="01R"), Draft(text="a"), "unknown_kind"),
        (_WRITER, msgspec.defstruct("Draft", [("text", str)])(text="a"), "schema_violation"),
        (_WRITER, Draft(text=float("nan")), "non_canonical_value"),
    ],
)
def test_an_event_that_breaks_the_declaration_is_recorded_as_invalid(
    record, producer, emitted, reason
):
    resolved = resolve(_PRODUCERS, record, Emission(producer, emitted))

    assert resolved.kind == PRODUCER_EMITTED_INVALID
    assert resolved.live_payload["reason"] == reason
    assert resolved.live_payload["producer"]["kind"] == producer.kind
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 126 leaves it. Old:

```
    phase.py
  view/
```

New:

```
    phase.py
    resolution.py
  view/
```

### Content assertions

- `sh -c '! grep -n "Registration" src/substrate/bus/resolution.py'`
- `test -s tests/bus/test_resolution.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/resolution.py tests/bus/test_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/resolution.py tests/bus/test_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the module yet.

## rules

- 11: how a message becomes an event is the Bus's knowledge, and the Bus reads the Producer itself for what it may emit.
- 12: the text is that of `payload_resolution.py`; `RecordWriter.offload` chooses the blob.
- 21: the tests give an emission and read the event.

## done criteria

The Bus has its own resolution, and it names no `Registration`.

## notes

`resolve` is `resolve_pending` under the verb the module is named for. `resolve_external` is public because `append_at_rest` uses it from card 139. Both go with the outside events in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
