---
id: 004
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 004 — conformance and the pipeline example import from event/lifecycle.py

## scope

`conformance/run_checks.py` and `examples/spec_references/pipeline.py` import the lifecycle names from `event/lifecycle.py`. `run_checks.py` takes `InvalidReason` from there too, not from `encoding.py`.

## prerequisites

- 003 (leaves one definition of each Struct)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `src/substrate/conformance/run_checks.py`
- `src/substrate/examples/spec_references/pipeline.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The check compares the recorded reason with the same string, `"unknown_kind"`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/run_checks.py`
- `src/substrate/examples/spec_references/pipeline.py`

### Edits

**`src/substrate/conformance/run_checks.py`**, lines 14–23. Old:

```python
from ..encoding import InvalidReason
from ..event.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
```

New:

```python
from ..event.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from ..event.lifecycle import InvalidReason, ProducerFailed
```

**`src/substrate/conformance/run_checks.py`**, lines 32–34 before the edit above. Old:

```python
from ..trigger import Once, PerEvent
from ..runtime.lifecycle_events import ProducerFailed
from ..runtime.run_result import RunStatus
```

New:

```python
from ..trigger import Once, PerEvent
from ..runtime.run_result import RunStatus
```

**`src/substrate/examples/spec_references/pipeline.py`**, line 24. Old:

```python
from substrate.runtime.lifecycle_events import ProducerEmittedInvalidEvent
```

New:

```python
from substrate.event.lifecycle import ProducerEmittedInvalidEvent
```

### Content assertions

- `sh -c '! grep -n "lifecycle_events\|encoding import" src/substrate/conformance/run_checks.py src/substrate/examples/spec_references/pipeline.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/run_checks.py src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/run_checks.py src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/conformance/test_conformance.py tests/examples/spec_references` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the two callers import from the part that owns the events, `from ..event.lifecycle import InvalidReason, ProducerFailed`.

## done criteria

Neither file names the old path.

## notes

`ANN401` is not checked on these two files: the form ignores `conformance` and `examples` by tree.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
