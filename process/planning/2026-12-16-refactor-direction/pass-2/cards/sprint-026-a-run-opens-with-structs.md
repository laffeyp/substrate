---
id: 026
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 026 — a run opens with lifecycle Structs

## scope

Finish `runtime/run_start.py`: an `OpeningFrame` holds the `LifecycleEvent` to record, `opening_frames` takes the `RunStarted` it yields first, and `fold_views` decodes each frame once with `msgspec.convert`. `Runtime._bootstrap` hands each event to the Bus.

## prerequisites

- 003 (leaves one definition of each Struct)
- 010, 011 (make the tests' frames whole)
- 019 (lets `process_event` take a Struct)
- 023 (gives `ProducerInput`)
- 025 (makes `run_manifest` return a `RunStarted`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and §2
- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/producer_input.py`
- `src/substrate/event/lifecycle.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same opening frames in the same order, each recorded before the next input is resolved.
- A resumed run's Views hold what they hold today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/execution.py`

### Edits

**`src/substrate/runtime/run_start.py`**, lines 7–38. Old:

```python
from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from ulid import ULID

from ..event import Event
from ..event.kinds import (
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from ..record.read_model import Record
from ..topology.registration import InitialReg
from ..utils import describe_error
from ..view.definition import ViewShape
from .lifecycle_events import INITIAL_TRIGGER_ID
from .producer_input import producer_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class OpeningFrame:
    kind: str
    payload: dict[str, Any]
    scheduled: tuple[str, Any, str, str | None] | None = None
```

New:

```python
from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import msgspec
from ulid import ULID

from ..event import Event
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import (
    INITIAL_TRIGGER_ID,
    InputBuildFailed,
    LifecycleEvent,
    RunStarted,
    TriggerFired,
)
from ..record.read_model import Record
from ..topology.registration import InitialReg
from ..utils import describe_error
from ..view.definition import ViewShape
from .producer_input import producer_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class OpeningFrame:
    event: LifecycleEvent
    scheduled: tuple[str, Any, str, str | None] | None = None
```

**`src/substrate/runtime/run_start.py`**, lines 52–83 before the edit above. Old:

```python
def opening_frames(
    record: RecordWriter,
    manifest: dict[str, Any],
    initials: list[InitialReg],
) -> Iterator[OpeningFrame]:
    yield OpeningFrame(RUN_STARTED, manifest)
    for init in initials:
        instance = str(ULID())
        try:
            input_fields, input_hash, input_copy = producer_input(record, init.input)
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            yield OpeningFrame(
                INPUT_BUILD_FAILED,
                {
                    "trigger_id": INITIAL_TRIGGER_ID,
                    "firing_key": INITIAL_TRIGGER_ID,
                    "error": describe_error(exc),
                },
            )
            continue
        yield OpeningFrame(
            TRIGGER_FIRED,
            {
                "trigger_id": INITIAL_TRIGGER_ID,
                "firing_key": INITIAL_TRIGGER_ID,
                "factory": init.kind,
                "instance": instance,
                **input_fields,
                "input_sha256": input_hash,
            },
            scheduled=(init.kind, input_copy, instance, None),
        )
```

New:

```python
def opening_frames(
    record: RecordWriter,
    opening: RunStarted,
    initials: list[InitialReg],
) -> Iterator[OpeningFrame]:
    yield OpeningFrame(opening)
    for init in initials:
        try:
            started_with = producer_input(record, init.input)
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            failed = InputBuildFailed(
                trigger_id=INITIAL_TRIGGER_ID,
                firing_key=INITIAL_TRIGGER_ID,
                error=describe_error(exc),
            )
            yield OpeningFrame(failed)
            continue
        fired = TriggerFired(
            trigger_id=INITIAL_TRIGGER_ID,
            firing_key=INITIAL_TRIGGER_ID,
            factory=init.kind,
            instance=str(ULID()),
            input_sha256=started_with.sha256,
            resolved_input=started_with.resolved_input,
            input_blob=started_with.input_blob,
        )
        yield OpeningFrame(fired, scheduled=(init.kind, started_with.copy, fired.instance, None))
```

**`src/substrate/runtime/run_start.py`**, lines 112–117 before the edits above, the end of the file. Old:

```python
def fold_views(envelopes: list[dict[str, Any]], views: dict[str, ViewShape]) -> None:
    for env in envelopes:
        for view in views.values():
            event = Event.from_envelope(env)
            if view.subscription.matches(event):
                view.update(event)
```

New:

```python
def fold_views(frames: list[dict[str, Any]], views: dict[str, ViewShape]) -> None:
    for frame in frames:
        event = msgspec.convert(frame, Event)
        for view in views.values():
            if view.subscription.matches(event):
                view.update(event)
```

**`src/substrate/runtime/execution.py`**, the imports as card 025 leaves them. Old:

```python
import msgspec
from ulid import ULID
```

New:

```python
from ulid import ULID
```

**`src/substrate/runtime/execution.py`**, the end of `_bootstrap` as card 025 leaves it. Old:

```python
        for frame in opening_frames(self._record, msgspec.to_builtins(opening), reg.initials):
            self._bus.process_event(Lifecycle(frame.kind, frame.payload))
```

New:

```python
        for frame in opening_frames(self._record, opening, reg.initials):
            self._bus.process_event(frame.event)
```

### Content assertions

- `sh -c '! grep -n "from_envelope\|lifecycle_events\|\"trigger_id\"" src/substrate/runtime/run_start.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_start.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_start.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record/test_topology_manifest.py tests/record/test_blob_claim_check.py tests/record/test_runs_on_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: msgspec decodes the frame, `event = msgspec.convert(frame, Event)`, once and not once for each View.
- 16: the opening is a `RunStarted` and each frame holds an event, `event: LifecycleEvent`; the instance is written once, in `fired`, and read from it.

## done criteria

`run_start.py` is finished: no lifecycle dict, no envelope helper, no import from the old lifecycle path.

## notes

`restore_run` is not touched: it counts the latest run's frames, which `RunSpan.frames` gives as dicts by the form.

The instance id was minted before the input was resolved and dropped when that failed; it is now minted when the input is ready. Nothing reads the dropped one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
