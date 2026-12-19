---
id: 145
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 145 — `runtime/payload_resolution.py` goes, and `runtime/exceptions.py` keeps one error

## scope

`runtime/payload_resolution.py` is removed: `bus/resolution.py` does its work. `_EventCapExceededError` goes from `runtime/exceptions.py`, because `producer/exceptions.py` has the one that is raised.

## prerequisites

- 129 (adds `EventCapExceededError`)
- 136, 137, 139, 141, 161 (remove the last importers of both)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/exceptions.py`
- `src/substrate/producer/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `RecordNotAtRestError` stays, with its two bases.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/exceptions.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Files removed

- `src/substrate/runtime/payload_resolution.py`

### Edits

`git rm src/substrate/runtime/payload_resolution.py`

**`src/substrate/runtime/exceptions.py`**, lines 3–19, the rest of the file. Old:

```python
"""The errors only the runtime raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass


class _EventCapExceededError(SubstrateError):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason
```

New:

```python
"""The error of `append_at_rest`, deprecated with it."""

from __future__ import annotations

from ..exceptions import SubstrateError


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 143 leaves it. Old:

```
    payload_resolution.py
    run_result.py
```

New:

```
    run_result.py
```

### Content assertions

- `sh -c '! git grep -nE "payload_resolution|_EventCapExceededError" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/test_structure.py tests/test_public_api.py tests/test_exceptions.py` returns 0

## observation contract

None; the card removes code that does not run.

## rules

- 11: code nobody uses is deleted.
- 16: the error over a cap has one definition.

## done criteria

`runtime/` holds the face, the outside events with their error, and the old paths of the run, its result and the lifecycle events.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file changes and one goes, one concept.
