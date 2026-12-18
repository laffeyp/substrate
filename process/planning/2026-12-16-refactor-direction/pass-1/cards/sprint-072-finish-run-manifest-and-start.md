# Sprint 072 — finish `runtime/run_manifest.py` and `runtime/run_start.py`

---
id: 072
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/run_manifest.py` and `src/substrate/runtime/run_start.py` import each name from its home, and `run_start.py` opens with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 002, 012, 020, 026, 031

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/run_manifest.py`
- `src/substrate/runtime/run_start.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so every opening frame is unchanged
- `record/read_model.py`, `view/definition.py` and `runtime/lifecycle_events.py` import neither of these modules; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_manifest.py`
- `src/substrate/runtime/run_start.py`

### Edits

`src/substrate/runtime/run_manifest.py`, line 12, old:

```python
from .._support.kinds import VOCAB_VERSION
```

New:

```python
from ..event.kinds import VOCAB_VERSION
```

`src/substrate/runtime/run_start.py`, lines 3–4, old:

```python
"""How a run opens: the frames a fresh run starts with, and the state a resumed run restores
from its record."""
```

New:

```python
"""How a run opens: the frames of a fresh run, and the state a resumed run restores."""
```

`src/substrate/runtime/run_start.py`, lines 14–29 of the file before this card, old:

```python
from .._support.limits import INITIAL_TRIGGER_ID
from ..event import Event
from .._support.errors import describe_error
from .._support.kinds import (
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from ..record.read_model import Record
from .producer_input import producer_input
from .._support.contracts import ViewShape
from ..topology.registration import InitialReg
```

New:

```python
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
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/run_manifest.py src/substrate/runtime/run_start.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_manifest.py src/substrate/runtime/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_manifest.py src/substrate/runtime/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/run_manifest.py src/substrate/runtime/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_manifest.py src/substrate/runtime/run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/run_manifest.py or runtime/run_start.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_topology_manifest.py tests/record/test_runs_on_a_record.py tests/kernel/test_resume.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The docstring of `run_manifest.py` is already one sentence with no history, and it stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
