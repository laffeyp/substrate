# Sprint 069 — finish `runtime/run_finalisation.py` and `runtime/run_terminator.py`

---
id: 069
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/run_finalisation.py` and `src/substrate/runtime/run_terminator.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 002, 008, 012, 013, 014

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/runtime/run_terminator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so every terminal frame is unchanged
- `runtime/lifecycle_events.py` and `runtime/run_result.py` import neither of these modules; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/runtime/run_terminator.py`

### Edits

`src/substrate/runtime/run_finalisation.py`, lines 3–4, old:

```python
"""What a run's terminal frames carry: the payloads the Runtime writes when the TerminationPolicy
ends or pauses the run, and when the writer fails."""
```

New:

```python
"""Builds the payloads a run's terminal frames carry when the run ends, pauses or fails."""
```

`src/substrate/runtime/run_finalisation.py`, lines 12–15 of the file before this card, old:

```python
from .._support.encoding import SafeCanonical, try_canonical
from .._support.errors import describe_error
from .._support.kinds import RunFailureReason
from ..termination.policy import Decision, TermContext, TerminationPolicy
```

New:

```python
from ..encoding import SafeCanonical, try_canonical
from ..termination.policy import Decision, TermContext, TerminationPolicy
from ..utils import describe_error
from .lifecycle_events import RunFailureReason
```

`src/substrate/runtime/run_terminator.py`, lines 3–14, old:

```python
"""How a run ends: consulting the TerminationPolicy, the stuck-quiescent guard, and the
kernel-error terminal frame (technical §6.1, §6.3).

The writer loop (substrate.bus.Bus) calls `consult` after each event and on each
quiescent idle poll, and `fail_stuck_quiescent` when the policy will never finalise. The
Runtime calls `record_kernel_error` when the writer itself raises. Each is a decision about
how the run ends, and each writes a terminal frame through the Bus. The terminator owns the
run's finalisation payload (`final_payload`, which becomes `RunResult.finalisation_payload`);
the run's phase and kernel-error text stay on the Runtime, which the Bus also reads, so the
terminator writes them through its Runtime reference. The payloads the frames carry are
built in `run_finalisation.py`.
"""
```

New:

```python
"""How a run ends: the TerminationPolicy is consulted and the terminal frames are written."""
```

`src/substrate/runtime/run_terminator.py`, lines 20–34 of the file before this card, old:

```python
from ..event import Event
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    RunPhase,
)
from .payload_resolution import Lifecycle, offload_payload
from .run_finalisation import (
    finalisation_payloads,
    kernel_error_terminal,
    matched_payload,
    stuck_quiescent_terminal,
)
from ..termination.policy import Decision, TermContext, TerminationPolicy
```

New:

```python
from ..event import Event
from ..event.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_FINALISED, TERMINATION_MATCHED
from ..termination.policy import Decision, TermContext, TerminationPolicy
from .payload_resolution import Lifecycle, offload_payload
from .run_finalisation import (
    finalisation_payloads,
    kernel_error_terminal,
    matched_payload,
    stuck_quiescent_terminal,
)
from .run_result import RunPhase
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/run_finalisation.py or runtime/run_terminator.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_liveness.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_cancel_others.py tests/kernel/test_resume.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
