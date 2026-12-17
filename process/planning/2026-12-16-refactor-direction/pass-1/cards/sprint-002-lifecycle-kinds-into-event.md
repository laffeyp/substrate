# Sprint 002 — the lifecycle kind vocabulary moves into `event.py`

```yaml
---
id: 002
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc`.

## scope

Move the 22 names of `src/substrate/_support/kinds.py` (the values an `Event.kind` takes for the reserved kinds, and the enums beside them) into `src/substrate/event.py`, and leave `src/substrate/_support/kinds.py` as a module that re-exports them. The property to check: every name `substrate._support.kinds` exports is the same object as the name in `substrate.event`, and the old file defines nothing.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/kinds.py` (96 lines)
- `src/substrate/event.py` (93 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- The value of every constant and enum member is unchanged; `VOCAB_VERSION` stays `"0.8"`.
- The two NOTE comments in `event.py` (above `from_envelope`, and above `class Subscription`) stay word for word where they are.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event.py`
- `src/substrate/_support/kinds.py`

### Steps

1. In `src/substrate/event.py`, line 14 reads `from typing import Any`. Put two lines above it, so that lines 14–16 read:

```python
import enum as _enum
from enum import StrEnum
from typing import Any
```

2. At the end of `src/substrate/event.py`, after the `}` that closes `build_envelope`, add two blank lines and then lines 24–96 of `src/substrate/_support/kinds.py`, unchanged: from the line `VOCAB_VERSION = "0.8"` to the last line, `        return self in (RunPhase.FINALISED, RunPhase.FAILED)`. Do not copy lines 1–23 (the licence, the docstring and the three import lines).
3. Replace the whole of `src/substrate/_support/kinds.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the kind vocabulary of `substrate.event` at its old path until the last importer has
moved."""

from ..event import (
    FAILURE_KINDS,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    LIFECYCLE_SCHEMA_VERSION,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    InvalidReason,
    RunFailureReason,
    RunPhase,
    RunStatus,
    is_reserved,
)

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
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/event.py src/substrate/_support/kinds.py`.

### Content assertions

- `grep -c '^VOCAB_VERSION = "0.8"$' src/substrate/event.py` prints `1`.
- `grep -c '^class RunPhase(_enum.StrEnum):$' src/substrate/event.py` prints `1`.
- `grep -c '# NOTE:' src/substrate/event.py` prints `2`.
- `sh -c "! grep -qE '^(class|def) |^[A-Z_]+ = |^[A-Z_]+: ' src/substrate/_support/kinds.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as n, substrate._support.kinds as o; assert len(o.__all__) == 22 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_vocabulary_parity.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_event_types.py tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; `RunStarted.config.vocab_version` is still written from `VOCAB_VERSION`.

## done criteria

`substrate.event` holds the kind vocabulary, `substrate._support.kinds` re-exports the same 22 objects, and every command above returns 0.

## notes

- Inventory instances N3 and D6. The docstring of `event.py` is set by sprint 033.
- `event.py` imports only `enum`, `typing` and `msgspec`, so the fold adds no import edge; `substrate._support` and `substrate.event` share the bottom layer of the import contract (`pyproject.toml:196`), where one may import the other.
- 18 chunk-1 files and 29 files outside the chunk still import `substrate._support.kinds` (inventory, "Importers"); they keep working through the re-export and move in later cards.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
