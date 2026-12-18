---
id: 020
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 020 — append_at_rest builds Events

## scope

Finish `runtime/external_event.py`: `append_at_rest` reads the record as Events, opens the next run with the recorded `RunStarted` changed by `msgspec.structs.replace`, restates a pause with its recorded payload and schema, and appends Events. The refusal message reads the reserved prefix from `event/kinds.py`.

## prerequisites

- 013 (lets `RecordWriter.append` take an Event)
- 019 (adds `ResolvedEvent` and `resolve_lifecycle`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change", §2, §6, §7
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/event/lifecycle.py`
- `tests/runtime/test_append_at_rest.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same frames in the same order, the same seq returned, the same refusals with the same text.
- The lock is released and the writer closed on every path.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/external_event.py`

### Edits

**`src/substrate/runtime/external_event.py`**, lines 7–30. Old:

```python
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import build_envelope
from ..event.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
from ..exceptions import RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import msgspec
from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import Event
from ..event.kinds import (
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
    lifecycle_schema,
)
from ..event.lifecycle import RunStarted, TerminationMatched
from ..exceptions import RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import BLOB_THRESHOLD_BYTES, ResolvedEvent, resolve_lifecycle
```

**`src/substrate/runtime/external_event.py`**, lines 55–57 before the edit above. Old:

```python
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved 'substrate.' "
                f"namespace; an external event must be an APPLICATION event, never a lifecycle "
                f"frame."
```

New:

```python
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved "
                f"{RESERVED_PREFIX!r} namespace; an external event must be an APPLICATION event, "
                f"never a lifecycle frame."
```

**`src/substrate/runtime/external_event.py`**, lines 74–154 before the edits above, the end of the file. Old:

```python
def _is_pause(envelope: dict[str, Any]) -> bool:
    payload = envelope.get("payload")
    return (
        envelope.get("kind") == TERMINATION_MATCHED
        and isinstance(payload, dict)
        and payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _next_run_frames(
    envelopes: list[dict[str, Any]], root: Path
) -> tuple[dict[str, Any], dict[str, Any]]:
    opening = next(e for e in reversed(envelopes) if e.get("kind") == RUN_STARTED)
    manifest = dict(resolve_blob_payload(opening["payload"], root))
    previous_run_id = manifest["run_id"]
    manifest["run_id"] = str(ULID())
    manifest["previous_run_id"] = previous_run_id
    manifest["config"] = {**manifest["config"], "vocab_version": VOCAB_VERSION}
    paused = next((e["payload"] for e in reversed(envelopes) if _is_pause(e)), None)
    if paused is None:
        paused = {
            "policy": manifest["topology"]["policies"][0],
            "decision": Decision.PAUSE_AWAIT_INPUT.value,
        }
    return manifest, paused


def append_at_rest(record_root: str | Path, event: Any) -> int:
    external = ExternalEvent(event, "at_rest")
    sc = external.validate()
    kind = external.kind
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        envelopes = recover_and_read(root, resolve_blobs=False)
        if not envelopes:
            raise RecordNotAtRestError(f"the record at {root} has no frames")
        last = envelopes[-1]
        last_kind = str(last.get("kind", ""))
        finalised = last_kind == RUN_FINALISED
        if not (finalised or _is_pause(last)):
            raise RecordNotAtRestError(f"the record at {root} ends with {last_kind!r}, not a pause")
        first = int(last["seq"]) + 1
        if finalised:
            manifest, paused = _next_run_frames(envelopes, root)
            opening = [(RUN_STARTED, f"{RUN_STARTED}@{LIFECYCLE_SCHEMA_VERSION}", manifest)]
            closing = (
                TERMINATION_MATCHED,
                f"{TERMINATION_MATCHED}@{LIFECYCLE_SCHEMA_VERSION}",
                paused,
            )
        else:
            opening = []
            closing = (
                last_kind,
                last.get("schema", f"{last_kind}@{LIFECYCLE_SCHEMA_VERSION}"),
                last["payload"],
            )
        record = RecordWriter(root, resume=True)
        try:
            if sc.nbytes <= BLOB_THRESHOLD_BYTES:
                disk_payload: Any = sc.builtins
            else:
                blob_reference = record.put_blob(sc.raw_bytes)
                disk_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            frames = [
                *opening,
                (kind, f"{kind}@{LIFECYCLE_SCHEMA_VERSION}", disk_payload),
                closing,
            ]
            for offset, (frame_kind, schema, payload) in enumerate(frames):
                record.append(
                    build_envelope(first + offset, frame_kind, schema, None, time.time(), payload)
                )
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return first + len(opening)
```

New:

```python
def _is_pause(event: Event) -> bool:
    return (
        event.kind == TERMINATION_MATCHED
        and event.payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _refuse_unless_at_rest(recorded: list[Event], root: Path) -> None:
    if not recorded:
        raise RecordNotAtRestError(f"the record at {root} has no frames")
    last = recorded[-1]
    if last.kind != RUN_FINALISED and not _is_pause(last):
        raise RecordNotAtRestError(f"the record at {root} ends with {last.kind!r}, not a pause")


def _latest_run_started(recorded: list[Event], root: Path) -> RunStarted:
    latest = next(event for event in reversed(recorded) if event.kind == RUN_STARTED)
    return msgspec.convert(resolve_blob_payload(latest.payload, root), RunStarted)


def _open_next_run(recorded: list[Event], root: Path) -> list[ResolvedEvent]:
    if recorded[-1].kind != RUN_FINALISED:
        return []
    previous = _latest_run_started(recorded, root)
    opening = msgspec.structs.replace(
        previous,
        run_id=str(ULID()),
        previous_run_id=previous.run_id,
        config={**previous.config, "vocab_version": VOCAB_VERSION},
    )
    return [resolve_lifecycle(opening)]


def _restate_pause(recorded: list[Event], root: Path) -> ResolvedEvent:
    pause = next((event for event in reversed(recorded) if _is_pause(event)), None)
    if pause is None:
        policy = _latest_run_started(recorded, root).topology.policies[0]
        return resolve_lifecycle(
            TerminationMatched(policy=policy, decision=Decision.PAUSE_AWAIT_INPUT.value)
        )
    return ResolvedEvent(
        kind=pause.kind,
        schema=pause.schema,
        producer=None,
        recorded_payload=pause.payload,
        live_payload=pause.payload,
    )


def _append(record: RecordWriter, seq: int, resolved: ResolvedEvent) -> None:
    record.append(
        Event(
            seq=seq,
            kind=resolved.kind,
            schema=resolved.schema,
            producer=resolved.producer,
            t=time.time(),
            payload=resolved.recorded_payload,
        )
    )


def append_at_rest(record_root: str | Path, event: object) -> int:
    external = ExternalEvent(event, "at_rest")
    canonical = external.validate()
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        recorded = [msgspec.convert(frame, Event) for frame in recover_and_read(root)]
        _refuse_unless_at_rest(recorded, root)
        opening = _open_next_run(recorded, root)
        pause = _restate_pause(recorded, root)
        first_seq = recorded[-1].seq + 1
        record = RecordWriter(root, resume=True)
        try:
            if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
                recorded_payload: Any = canonical.builtins
            else:
                blob_reference = record.put_blob(canonical.raw_bytes)
                recorded_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            added = ResolvedEvent(
                kind=external.kind,
                schema=lifecycle_schema(external.kind),
                producer=None,
                recorded_payload=recorded_payload,
                live_payload=canonical.builtins,
            )
            for seq, resolved in enumerate([*opening, added, pause], start=first_seq):
                _append(record, seq, resolved)
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return first_seq + len(opening)
```

### Content assertions

- `sh -c '! grep -n "envelope\|LIFECYCLE_SCHEMA_VERSION\|reserved .substrate" src/substrate/runtime/external_event.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/runtime/test_external_event.py tests/runtime/test_run_finalised_is_terminal.py tests/record/test_runs_on_a_record.py tests/record/test_damage_inside_a_record.py tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the opening of the next run is the recorded one changed by msgspec, `msgspec.structs.replace(previous, run_id=…, previous_run_id=previous.run_id, …)`.
- 14: each step has its name, `_refuse_unless_at_rest`, `_open_next_run`, `_restate_pause`, `_append`; a bad case raises first.
- 16: the record is decoded once, where it is read, `[msgspec.convert(frame, Event) for frame in recover_and_read(root)]`.
- 19: the lock and the writer are given back in `finally`, as they were.

## done criteria

`append_at_rest` builds no envelope and no lifecycle dict, and the tests of records at rest pass.

## notes

`RunStarted` drops a field it does not name, so a recorded opening with an extra field would lose it in the next run's opening; no version of the vocabulary has one. `topology.policies` holds the run's one policy name.

The choice between an inline payload and a blob stays written out in `append_at_rest`, though `payload_resolution._resolve_external` makes the same one: the form leaves the three copies of that choice to pass 3.

In the old code a pause restated after a finalised run took the schema of the current version, and one restated at a pause kept its own. The form asks for the recorded schema in both cases. The two agree while there is one version of the lifecycle schema.

The `NOTE` above `ExternalEvent` stays; its subject is not in this pass. `ExternalEvent.event` is a field and keeps `Any`. The file is finished here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
