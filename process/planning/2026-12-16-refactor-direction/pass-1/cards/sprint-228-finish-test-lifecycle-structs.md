# Sprint 228 — finish `tests/kernel/test_lifecycle_structs.py`

---
id: 228
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_lifecycle_structs.py` imports its kinds, reasons and `canonical_bytes` from the modules that define them, and opens with one sentence saying what it tests.

## prerequisites

- 008 (defines `canonical_bytes` in `src/substrate/encoding.py`)
- 009 (defines `InvalidReason` there)
- 012 (creates `src/substrate/event/kinds.py`)
- 014 (defines `RunFailureReason` in `src/substrate/runtime/lifecycle_events.py`)

## context_files

- `tests/kernel/test_lifecycle_structs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_lifecycle_structs.py`

### Invariants

- No case in `_CASES` and no assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_lifecycle_structs.py`

### Edits

Lines 3–12, old:

```python
"""Byte-identity characterization for the twelve lifecycle Structs (card 366, stage 3).

Each case builds a payload the way the emit site builds it today (a dict literal from
`kernel/sequencer.py` / `kernel/runtime.py`) AND the same payload as the new
`substrate.lifecycle` Struct, then encodes both through `encoding.canonical_bytes` (the
RFC-8785 pipeline) and asserts the bytes are equal. Twelve kinds, every optional-field
variant the emit sites produce, and the `UNSET`-vs-`None` demonstration on TriggerFired.

The dicts here are transcribed from the emit sites, not copied from any run record.
"""
```

New:

```python
"""Tests that each lifecycle event Struct encodes to the same bytes as its payload dict."""
```

Lines 19–38, old:

```python
from substrate.runtime import lifecycle_events as lifecycle
from substrate._support.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    InvalidReason,
    RunFailureReason,
)
from substrate._support.encoding import canonical_bytes
from substrate.event import ProducerRef
```

New:

```python
from substrate.runtime import lifecycle_events as lifecycle
from substrate.runtime.lifecycle_events import RunFailureReason
from substrate.event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from substrate.encoding import InvalidReason, canonical_bytes
from substrate.event import ProducerRef
```

### Content assertions

- `grep -qxF '"""Tests that each lifecycle event Struct encodes to the same bytes as its payload dict."""' tests/kernel/test_lifecycle_structs.py` returns 0
- `grep -qxF 'from substrate.encoding import InvalidReason, canonical_bytes' tests/kernel/test_lifecycle_structs.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_lifecycle_structs.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_lifecycle_structs.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

The old docstring names `kernel/sequencer.py`, `kernel/runtime.py` and `substrate.lifecycle`, none of which exists.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
