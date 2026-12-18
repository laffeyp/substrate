# Sprint 047 — finish `substrate/__init__.py`

---
id: 047
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/__init__.py` imports every name from its home and opens with one sentence. The checkable property: the file names no `_support` module, and `__all__` is unchanged.

## prerequisites

- 002, 006, 012, 013, 019, 028, 031, 034, 036, 037

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `substrate` exports the same 117 names, each the same object
- the first import is still `producer.embedded`, so the modules load in an order each earlier card has run

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`

### Edits

Line numbers are the file before this card.

Lines 3–60, old:

```python
"""Substrate — a concurrent streaming dataflow runtime.

You bring computations (Producers) that take typed input and emit a stream of
typed Events; the runtime runs them concurrently, coordinates them through a
single totally-ordered append-only Bus, and creates new Producers dynamically
when Predicates over Views of the log are satisfied (Triggers). All state lives
on the log; the persisted run record is the canonical account of what happened.

The public API is the names in `__all__`, each described in `docs/api.md`. The
kernel spec (v15), product spec (DRAFT 7), technical spec (DRAFT 5) and the
locked vocabulary at process/signals/current.json govern the code behind them.
"""

from .producer.embedded import (
    Embedded,
    EmbeddedInput,
    EmbeddedRunFailed,
    InnerRootRequired,
    embedded_substrate,
)
from .producer.failure import on_failure
from .installation.home import substrate_home
from .topology.join import Join
from .bus import Bus
from ._support.limits import BLOB_THRESHOLD_BYTES
from .trigger.context import Ctx
from .event import BlobRef, Event, Subscription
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
from ._support.kinds import (
    LIFECYCLE_KINDS,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunStatus,
)
```

New:

```python
"""Substrate runs Producers concurrently on one ordered, append-only Bus and records the run."""

from .producer.embedded import Embedded, EmbeddedInput, embedded_substrate
from .producer.exceptions import EmbeddedRunFailed, InnerRootRequired
from .producer.failure import on_failure
from .installation.home import substrate_home
from .topology.join import Join
from .bus import Bus
from .bus.exceptions import ReentrantAppendError
from .runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from .trigger.context import Ctx
from .event import BlobRef, Event, Subscription
from .exceptions import (
    BusLockedError,
    CRCMismatchError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    RegistrationError,
    SequenceOutOfRange,
    SubstrateError,
    UnsupportedPlatformError,
)
from .record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    ReplayError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
from .utils import describe_error
from .runtime.exceptions import RecordNotAtRestError
from .runtime.external_event import ExternalEvent, append_at_rest
from .event.kinds import (
    LIFECYCLE_KINDS,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
```

Lines 78–82, old:

```python
from ._support.names import ViewName
from .producer.definition import Producer
from .topology.registration import Budget, Cap, Registration, RegistrationError
from .route import Route, Slot
from .runtime.run_result import RunResult, current_record_root
```

New:

```python
from .producer.definition import Producer
from .topology.registration import Budget, Cap, Registration
from .route import Route, Slot
from .runtime.run_result import RunResult, RunStatus, current_record_root
```

Line 88, old:

```python
from .view.definition import View
```

New:

```python
from .view.definition import View, ViewName
```

Line 106, old:

```python
from .record.replay import ReplayError, ReplayResult, assert_replayable, replay
```

New:

```python
from .record.replay import ReplayResult, assert_replayable, replay
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/__init__.py'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import substrate as s; assert len(s.__all__) == len(set(s.__all__)) == 117 and all(hasattr(s, n) for n in s.__all__)"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[__init__.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/library/test_guides_import.py tests/library/test_composition.py tests/command_line/test_main_module.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The package face meets the form with the same names, and the checks return 0.

## notes

After this card, of the `core` group's modules only `_support/` itself and `predicate/definition.py` (card 048) still name `_support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
