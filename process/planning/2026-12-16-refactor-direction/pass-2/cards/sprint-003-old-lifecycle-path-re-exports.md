---
id: 003
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 003 — the old lifecycle path re-exports the new module

## scope

`runtime/lifecycle_events.py` defines nothing and re-exports the names it defined from `event/lifecycle.py`. The vocabulary parity test reads the module where the Structs are now defined.

## prerequisites

- 002 (creates `event/lifecycle.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change" and §2
- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/event/lifecycle.py`
- `tests/event/test_vocabulary_parity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.runtime.lifecycle_events` stays importable with every name it defined; `substrate-ui/substrate_boundary.py:51` imports `ProducerCancelled` from it.
- Each lifecycle Struct is defined once.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/lifecycle_events.py`
- `tests/event/test_vocabulary_parity.py`

### Edits

**`src/substrate/runtime/lifecycle_events.py`**, the whole file, lines 1–203 as they stand at `2ffa17b3`, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the lifecycle events of `event/lifecycle.py` for importers outside the library."""

from ..event.lifecycle import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    Fingerprint,
    InjectionApplied,
    InputBuildFailed,
    PredicateQuarantined,
    ProducerCancelled,
    ProducerCompleted,
    ProducerEmittedInvalidEvent,
    ProducerFailed,
    ProducerKindManifest,
    ProducerStarted,
    RouteManifest,
    RunFailureReason,
    RunFinalised,
    RunStarted,
    TerminationMatched,
    TopologyManifest,
    TriggerFired,
    TriggerManifest,
)

__all__ = [
    "Fingerprint",
    "INITIAL_TRIGGER_ID",
    "InjectionApplied",
    "InputBuildFailed",
    "LIFECYCLE_STRUCT_BY_KIND",
    "PredicateQuarantined",
    "ProducerCancelled",
    "ProducerCompleted",
    "ProducerEmittedInvalidEvent",
    "ProducerFailed",
    "ProducerKindManifest",
    "ProducerStarted",
    "RouteManifest",
    "RunFailureReason",
    "RunFinalised",
    "RunStarted",
    "TerminationMatched",
    "TopologyManifest",
    "TriggerFired",
    "TriggerManifest",
]
```

**`tests/event/test_vocabulary_parity.py`**, line 12. Old:

```python
import substrate.runtime.lifecycle_events as lifecycle
```

New:

```python
import substrate.event.lifecycle as lifecycle
```

### Content assertions

- `sh -c '! grep -nE "^class |NOTE" src/substrate/runtime/lifecycle_events.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event.lifecycle as new, substrate.runtime.lifecycle_events as old; raise SystemExit(any(getattr(old, n) is not getattr(new, n) for n in old.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/lifecycle_events.py tests/event/test_vocabulary_parity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/lifecycle_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/lifecycle_events.py tests/event/test_vocabulary_parity.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/event tests/runtime/test_lifecycle_structs.py tests/record/test_record_read_model.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: each Struct has one home; the old path holds only `from ..event.lifecycle import (…)`.

## done criteria

One definition of each lifecycle Struct remains, and the old import path gives that definition.

## notes

The parity test selects classes whose `__module__` is the module it reads, so it must move in the same card that empties the old module. The old file's `NOTE` asks why the lifecycle events live in the runtime; they no longer do, so the note goes with the definitions. `InvalidReason` was only imported by the old module, not defined there, so the old path does not offer it; no importer takes it from there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
