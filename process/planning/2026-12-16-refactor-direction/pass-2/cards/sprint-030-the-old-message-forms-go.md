---
id: 030
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 030 — Lifecycle and append_envelope go

## scope

The class `Lifecycle`, `Bus.append_envelope` and the dict form of a Producer's identity in `Bus.submit_emission` are removed. This ends the parallel change card 019 began.

## prerequisites

- 021, 024, 025, 026, 027, 028 (move every user to the new forms)
- 035 (takes `Lifecycle` off the face of `runtime/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and §2
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/bus/bus.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every message the Bus takes is an `Emission`, an `ExternalEmission` or a lifecycle Struct.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/bus/bus.py`

### Edits

**`src/substrate/runtime/payload_resolution.py`**, as card 019 leaves it. Old:

```python
@dataclass(frozen=True)
class Lifecycle:
    kind: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class ResolvedEvent:
```

New:

```python
@dataclass(frozen=True)
class ResolvedEvent:
```

**`src/substrate/runtime/payload_resolution.py`**, `resolve_pending`. Old:

```python
    pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(registration, record, pending)
    if isinstance(pending, ExternalEmission):
        return _resolve_external(record, pending)
    if isinstance(pending, Lifecycle):
        return _resolve_payload_dict(record, pending)
    return resolve_lifecycle(pending)
```

New:

```python
    pending: Emission | ExternalEmission | LifecycleEvent,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(registration, record, pending)
    if isinstance(pending, ExternalEmission):
        return _resolve_external(record, pending)
    return resolve_lifecycle(pending)
```

**`src/substrate/runtime/payload_resolution.py`**, after `resolve_lifecycle`. Old:

```python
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
```

New:

```python
def _resolve_external(record: RecordWriter, external: ExternalEmission) -> ResolvedEvent:
```

**`src/substrate/bus/bus.py`**, in the imports as card 019 leaves them. Old:

```python
from ..runtime.payload_resolution import (
    Emission,
    ExternalEmission,
    Lifecycle,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
```

New:

```python
from ..runtime.payload_resolution import (
    Emission,
    ExternalEmission,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
```

**`src/substrate/bus/bus.py`**, in `Bus.__init__`. Old:

```python
        self.inbox: asyncio.Queue[Any] = asyncio.Queue()
```

New:

```python
        self.inbox: asyncio.Queue[Emission | ExternalEmission | LifecycleEvent] = asyncio.Queue()
```

**`src/substrate/bus/bus.py`**, `submit_emission` as card 019 leaves it. Old:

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

New:

```python
    async def submit_emission(self, producer: ProducerRef, emitted: object) -> None:
        if self.in_cycle:
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self.credits.acquire()
        self.inbox.put_nowait(Emission(producer, emitted))
```

**`src/substrate/bus/bus.py`**, the signature of `process_event` as card 019 leaves it. Old:

```python
    def process_event(
        self, pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle
    ) -> None:
```

New:

```python
    def process_event(self, pending: Emission | ExternalEmission | LifecycleEvent) -> None:
```

**`src/substrate/bus/bus.py`**, before `write_event`. Old:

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
```

New:

```python
    def write_event(self, resolved: ResolvedEvent) -> Event:
```

### Content assertions

- `sh -c '! git grep -nE "append_envelope|class Lifecycle|Lifecycle[(]" -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record tests/producer tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the old forms have no user, so they are deleted.
- 16: the queue says what it holds, `asyncio.Queue[Emission | ExternalEmission | LifecycleEvent]`.

## done criteria

No `Lifecycle` message, no `append_envelope` and no dict of a Producer's identity is left in the library's inside.

## notes

`is_reserved` is still used in `payload_resolution.py`, by `_declared_version`. `Any` is still used in `bus.py`, for the tuple in `scheduled` and the dict `staged`, which pass 3 takes. `payload_resolution.py` is finished here, and `bus.py` for this group; `context` changes `evaluate_triggers` and its import next.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
