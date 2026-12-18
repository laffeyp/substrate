# Sprint 074 — finish `runtime/execution.py`

---
id: 074
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/execution.py` imports each name from its home and opens with one sentence. The checkable property: the file does not name `_support`, and it passes the form checks.

## prerequisites

- 002, 004, 012, 013, 021, 031, 035

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/execution.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- no module that `execution.py` imports at run time imports `execution.py`: `bus/bus.py`, `run_result.py` and `run_terminator.py` name it for type checking only; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/execution.py`

### Edits

Lines 3–23, old:

```python
"""The Runtime: run lifecycle, the writer loop, Producer tasks, termination (technical §6, §7).

One asyncio event loop. Exactly one writer driving the append cycle; N Producer tasks
that emit by submitting to a credit-gated inbox (the credit pool = the admission bound;
control/lifecycle messages bypass credits, so a full admission queue cannot starve them
— technical §6.1). The Bus (substrate.bus.Bus) is the single writer: it owns
admission, submission, the writer loop, the sequence counter and the six-step append
cycle. The ProducerSupervisor (substrate.runtime.producer_supervisor.ProducerSupervisor) owns the
Producer tasks, their wall-clock and event-count budgets, and cancellation. The Runtime
owns the run lifecycle, locking, and termination; it constructs the Bus and the supervisor,
wires them together, delegates each event to the Bus and each cancellation to the supervisor.

The run's outcome and identity fields — the lifecycle `_phase` (a RunPhase enum, no ad-hoc
booleans), `_record_closed`, `_kernel_error`, the last/final-event pointers, the `_run_id`
and `_replay_ceiling` — live on the Runtime (
dissolved the former per-run state bag onto its deciders; the admission/sequencing/cycle/firing
state went to the Bus). They are established in `_drive`; `_established` marks the point past
which they are live, the same sentinel the old `st is None` check served. How the run ends — the
TerminationPolicy consultation, the stuck-quiescent guard, the kernel-error frame and the
finalisation payload — is the `RunTerminator`'s (`run_terminator.py`), on `Runtime.terminator`.
"""
```

New:

```python
"""The Runtime opens the record of one run, builds its Bus and Producer supervisor, and runs it."""
```

Lines 34–50 as card 021 leaves them, old:

```python
from .._support.kinds import RUN_STARTED, RunStatus
from .external_event import ExternalEvent
from .._support.errors import FsyncError, describe_error
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, recover_open_segment
from ..record.record_writer import FsyncPolicy, Interval, RecordWriter
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..event import Event
from .._support.kinds import RunPhase
from ..bus import Bus
from .payload_resolution import Lifecycle
from .run_manifest import run_manifest
from .run_result import CURRENT_RUNTIME, RunResult
from .run_start import fold_views, opening_frames, restore_run
from .run_terminator import RunTerminator
from .producer_supervisor import ProducerSupervisor
from ..topology.registration import Registrable, Registration, RegistrationError
```

New:

```python
from ..bus import Bus
from ..event import Event
from ..event.kinds import RUN_STARTED
from ..exceptions import FsyncError, RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, recover_open_segment
from ..record.record_writer import FsyncPolicy, Interval, RecordWriter
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..topology.registration import Registrable, Registration
from ..utils import describe_error
from .external_event import ExternalEvent
from .payload_resolution import Lifecycle
from .producer_supervisor import ProducerSupervisor
from .run_manifest import run_manifest
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus
from .run_start import fold_views, opening_frames, restore_run
from .run_terminator import RunTerminator
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/execution.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/execution.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_resume.py tests/kernel/test_inject_event.py tests/kernel/test_external_event.py tests/kernel/test_locking.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_storage_and_cooldown.py tests/library/test_composition.py tests/record/test_sidecar.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The module meets the form, and the checks return 0.

## notes

`BUDGET_US` and `HYSTERESIS_K`, which card 021 put in this module, stay where they are.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
