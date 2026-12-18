---
id: 035
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 035 — the face of runtime names its own modules only

## scope

`runtime/__init__.py` no longer names the lifecycle events or `Lifecycle`, and names `ExternalEmission`, `ResolvedEvent` and `resolve_lifecycle`. `substrate/__init__.py` takes its four lifecycle Structs from `event/lifecycle.py`.

## prerequisites

- 003 (leaves one definition of each Struct)
- 019 (adds the three names)

Built after 029 and before 030.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change" and §2
- `src/substrate/runtime/__init__.py`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` does not change, and each of its names is the object it was.
- `substrate.runtime.lifecycle_events` stays importable.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/__init__.py`
- `src/substrate/__init__.py`

### Edits

**`src/substrate/runtime/__init__.py`**, the whole file, lines 1–69 as they stand at `2ffa17b3`, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The runtime: payload resolution, Trigger firing, outside events, and a run's phase and result."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .payload_resolution import (
    BLOB_THRESHOLD_BYTES,
    Emission,
    ExternalEmission,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root
from .subscription_index import SubscriptionIndex
from .trigger_firing import Firing

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "CURRENT_RUNTIME",
    "Emission",
    "ExternalEmission",
    "ExternalEvent",
    "Firing",
    "RecordNotAtRestError",
    "ResolvedEvent",
    "RunPhase",
    "RunResult",
    "RunStatus",
    "SubscriptionIndex",
    "append_at_rest",
    "current_record_root",
    "resolve_lifecycle",
    "resolve_pending",
]
```

**`src/substrate/__init__.py`**, line 49. Old:

```python
from .runtime.lifecycle_events import (
    ProducerCancelled,
```

New:

```python
from .event.lifecycle import (
    ProducerCancelled,
```

### Content assertions

- `sh -c '! git grep -n "lifecycle_events" -- src/substrate'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; from substrate.runtime.lifecycle_events import ProducerCancelled; raise SystemExit(substrate.ProducerCancelled is not ProducerCancelled)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/__init__.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/__init__.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_public_api.py tests/test_guides_import.py tests/test_installed_public_examples.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: a package's face names what the package owns; the lifecycle events are on the face of `event/`.

## done criteria

No module of the library imports from `runtime/lifecycle_events.py`; it serves importers outside.

## notes

`git grep -nP "from (substrate|\.+)\.?runtime import"` finds no importer that takes a lifecycle name from the face of `runtime/`; the one hit, in `tests/runtime/test_lifecycle_structs.py`, imported the submodule and is gone with card 007. The first assertion needs cards 004, 008, 016, 019, 021, 025 and 026 built, which the order in the deck gives.

The face names the three new names because the Bus, outside `runtime/`, uses them, as it uses `Emission`.

Nothing in the load order depends on the lines removed. `substrate/__init__.py` loads `producer.embedded` first, which loads `record/`, whole and without `runtime/` since card 016; then `runtime/`, whose face loads `external_event`, `payload_resolution`, `run_result`, `subscription_index` and `trigger_firing`, none of which imports `bus/` or `topology/` at run time.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
