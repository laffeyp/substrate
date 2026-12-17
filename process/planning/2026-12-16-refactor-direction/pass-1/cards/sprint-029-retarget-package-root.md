# Sprint 029 — `substrate/__init__.py` imports from the new places

```yaml
---
id: 029
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001–004, 010–012 and 015 leave it.

## scope

Change the imports in `src/substrate/__init__.py` that name `substrate._support`, `substrate.producer.failure`, or a module that no longer defines the exception it is asked for, so each names the module that now defines the thing. `__all__` is not touched. The property to check: the file no longer contains `_support`, and `substrate.__all__` is the same 117 names, each still an attribute.

## prerequisites

- 001 (`exceptions.py`), 002 (kinds in `event.py`), 003 (`limits.py`), 004 (`names.py`)
- 010 (`topology/exceptions.py`), 011 (`runtime/exceptions.py`), 012 (`EmbeddedRunFailed`, `InnerRootRequired` in `exceptions.py`)
- 015 (`substrate.producer` lists `on_failure`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/__init__.py` (253 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- Lines 135–253 (`__all__`) and lines 125–133 (`__version__`) do not change.
- The order of the import statements does not change; `.producer.embedded` stays the first.
- The docstring (lines 3–14) is not touched here; sprint 034 sets it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`

### Steps

1. Replace lines 16–23.

   Old:

```python
from .producer.embedded import (
    Embedded,
    EmbeddedInput,
    EmbeddedRunFailed,
    InnerRootRequired,
    embedded_substrate,
)
from .producer.failure import on_failure
```

   New:

```python
from .producer.embedded import (
    Embedded,
    EmbeddedInput,
    embedded_substrate,
)
from .producer import on_failure
```

2. Change the line `from ._support.limits import BLOB_THRESHOLD_BYTES` (line 27 before step 1).

   New:

```python
from .limits import BLOB_THRESHOLD_BYTES
```

3. Replace the import that opens `from ._support.errors import (` and the line after its `)` (lines 30–48 before step 1).

   Old:

```python
from ._support.errors import (
    BusLockedError,
    CRCMismatchError,
    FrameTooLargeError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReentrantAppendError,
    SegmentDamagedError,
    SequenceOutOfRange,
    SubstrateError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
    describe_error,
)
from .runtime.external_event import ExternalEvent, RecordNotAtRestError, append_at_rest
```

   New:

```python
from .exceptions import (
    BusLockedError,
    CRCMismatchError,
    EmbeddedRunFailed,
    FrameTooLargeError,
    FsyncError,
    InnerRootRequired,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReentrantAppendError,
    SegmentDamagedError,
    SequenceOutOfRange,
    SubstrateError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
    describe_error,
)
from .runtime.exceptions import RecordNotAtRestError
from .runtime.external_event import ExternalEvent, append_at_rest
```

4. Change the first line of the next import (line 49 before step 1); its ten names and its `)` stay.

   Old:

```python
from ._support.kinds import (
```

   New:

```python
from .event import (
```

5. Change the line `from ._support.names import ViewName` (line 78 before step 1).

   New:

```python
from .names import ViewName
```

6. Replace the line `from .topology.registration import Budget, Cap, Registration, RegistrationError` (line 80 before step 1).

   New:

```python
from .topology.exceptions import RegistrationError
from .topology.registration import Budget, Cap, Registration
```

7. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/__init__.py`.

### Content assertions

- `sh -c "! grep -qE '_support|producer\.failure' src/substrate/__init__.py"` returns 0.
- `grep -c '^from .exceptions import ($' src/substrate/__init__.py` prints `1`.
- `grep -c '^from .producer.embedded import ($' src/substrate/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x; assert len(substrate.__all__) == 117 and len(set(substrate.__all__)) == 117; assert all(hasattr(substrate, n) for n in substrate.__all__); assert substrate.SubstrateError is x.SubstrateError and substrate.EmbeddedRunFailed is x.EmbeddedRunFailed"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_error_hierarchy.py tests/kernel/test_typed_topology.py tests/record/test_unsupported_frame_version.py tests/command_line/test_main_module.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`substrate/__init__.py` names none of the old paths, exports the same 117 names, and every command above returns 0.

## notes

- This is the importer every substrate-ui file reaches first (274 of its import lines read `from substrate import ...`). No name in `__all__` moves, so no substrate-ui file changes.
- `from .producer import on_failure` names the package, not a module inside it, so the line holds when `producer/` becomes `producer.py`.
- The imports of `.producer.definition`, `.predicate.definition`, `.view.definition`, `.view.standard`, `.trigger.context` and `.topology.join` are left for the cards that collapse those packages (deck, remaining cards).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
