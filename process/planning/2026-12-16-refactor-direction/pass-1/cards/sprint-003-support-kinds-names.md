# Sprint 003 — `_support/kinds.py` states its names

---
id: 003
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/_support/kinds.py` lists its 22 names in `__all__`. Cards 009, 012, 013 and 014 then move 21 of them to their homes, and the list makes each one an explicit re-export at the old path, which `mypy --strict` asks for. The checkable property: `__all__` holds the 22 names and every one is bound.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no definition changes

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/kinds.py`

### Edits

`src/substrate/_support/kinds.py`, lines 21–24, old:

```python
import enum as _enum
from enum import StrEnum

VOCAB_VERSION = "0.8"
```

New:

```python
import enum as _enum
from enum import StrEnum

__all__ = [
    "FAILURE_KINDS",
    "INJECTION_APPLIED",
    "INPUT_BUILD_FAILED",
    "LIFECYCLE_KINDS",
    "LIFECYCLE_SCHEMA_VERSION",
    "PREDICATE_QUARANTINED",
    "PRODUCER_CANCELLED",
    "PRODUCER_COMPLETED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_FAILED",
    "PRODUCER_STARTED",
    "RESERVED_PREFIX",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "InvalidReason",
    "RunFailureReason",
    "RunPhase",
    "RunStatus",
    "is_reserved",
]

VOCAB_VERSION = "0.8"
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate._support import kinds; assert len(kinds.__all__) == 22 and all(hasattr(kinds, n) for n in kinds.__all__)"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_vocabulary_parity.py tests/kernel/test_lifecycle_structs.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The module states its names, and the checks return 0.

## notes

The closing cards remove `_support/`, so no card runs `ruff-form.toml` or the structure test on it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
