---
id: 025
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 025 — run_manifest returns the RunStarted it builds

## scope

`run_manifest` returns its `RunStarted`, not the dict made from it, and imports the Structs from `event/lifecycle.py`. `Runtime._resume_bootstrap` hands that Struct to the Bus. `_bootstrap` still gives `opening_frames` a dict, until card 026.

## prerequisites

- 003 (leaves one definition of each Struct)
- 019 (lets `process_event` take a Struct)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2 and §5
- `src/substrate/runtime/run_manifest.py`
- `src/substrate/runtime/execution.py`
- `src/substrate/event/lifecycle.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same `RunStarted` payload for a fresh run and for a resumed one.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_manifest.py`
- `src/substrate/runtime/execution.py`

### Edits

**`src/substrate/runtime/run_manifest.py`**, lines 12–22. Old:

```python
from ..event.kinds import VOCAB_VERSION
from .lifecycle_events import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    RunStarted,
    TopologyManifest,
    TriggerManifest,
)
from ..record.record_writer import FsyncPolicy
from ..topology.registration import Registration
```

New:

```python
from ..event.kinds import VOCAB_VERSION
from ..event.lifecycle import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    RunStarted,
    TopologyManifest,
    TriggerManifest,
)
from ..record.record_writer import FsyncPolicy
from ..topology.registration import Registration
```

**`src/substrate/runtime/run_manifest.py`**, line 37. Old:

```python
) -> dict[str, Any]:
```

New:

```python
) -> RunStarted:
```

**`src/substrate/runtime/run_manifest.py`**, line 62. Old:

```python
    manifest = RunStarted(
```

New:

```python
    return RunStarted(
```

**`src/substrate/runtime/run_manifest.py`**, lines 95–98, the end of the file. Old:

```python
            "vocab_version": VOCAB_VERSION,
        },
    )
    return msgspec.to_builtins(manifest)  # type: ignore[no-any-return]
```

New:

```python
            "vocab_version": VOCAB_VERSION,
        },
    )
```

**`src/substrate/runtime/execution.py`**, lines 12–17. Old:

```python
from ulid import ULID

from ..bus import Bus
from ..event import Event
from ..event.kinds import RUN_STARTED
from ..exceptions import FsyncError, RegistrationError
```

New:

```python
import msgspec
from ulid import ULID

from ..bus import Bus
from ..event import Event
from ..exceptions import FsyncError, RegistrationError
```

**`src/substrate/runtime/execution.py`**, lines 200–201 before the edit above, in `_bootstrap`. Old:

```python
    def _bootstrap(self, reg: Registration) -> None:
        manifest = run_manifest(
```

New:

```python
    def _bootstrap(self, reg: Registration) -> None:
        opening = run_manifest(
```

**`src/substrate/runtime/execution.py`**, line 212. Old:

```python
        for frame in opening_frames(self._record, manifest, reg.initials):
```

New:

```python
        for frame in opening_frames(self._record, msgspec.to_builtins(opening), reg.initials):
```

**`src/substrate/runtime/execution.py`**, line 223, in `_resume_bootstrap`. Old:

```python
            manifest = run_manifest(
```

New:

```python
            opening = run_manifest(
```

**`src/substrate/runtime/execution.py`**, line 235. Old:

```python
            bus.process_event(Lifecycle(RUN_STARTED, manifest))
```

New:

```python
            bus.process_event(opening)
```

### Content assertions

- `sh -c '! grep -n "to_builtins\|lifecycle_events\|type: ignore" src/substrate/runtime/run_manifest.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_manifest.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_manifest.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record/test_topology_manifest.py tests/record/test_runs_on_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the opening event keeps its type from where it is built, `) -> RunStarted:`.

## done criteria

`run_manifest` returns a `RunStarted`, and a resumed run's opening reaches the Bus as one.

## notes

`CHUNKS.md` has this group change only the import of `run_manifest.py`. Its return type changes too, because `opening_frames` is to take a `RunStarted` and this function is where one is built. The group `context` deletes the module, and with it the two `Any`s of `_no_desc`, so `ANN401` is not checked here.

`Any` stays in `run_manifest.py` for `_no_desc`, and `msgspec` for `msgspec.json.schema`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
