---
id: 007
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 007 — the lifecycle Struct and liveness tests import from event/lifecycle.py

## scope

`tests/runtime/test_lifecycle_structs.py` and `tests/runtime/test_runtime_liveness.py` import the lifecycle names, `InvalidReason` among them, from `substrate.event.lifecycle`.

## prerequisites

- 003 (leaves one definition of each Struct)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `tests/runtime/test_lifecycle_structs.py`
- `tests/runtime/test_runtime_liveness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test body changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_lifecycle_structs.py`
- `tests/runtime/test_runtime_liveness.py`

### Edits

**`tests/runtime/test_lifecycle_structs.py`**, lines 10–11. Old:

```python
from substrate.runtime import lifecycle_events as lifecycle
from substrate.runtime.lifecycle_events import RunFailureReason
```

New:

```python
from substrate.event import lifecycle
from substrate.event.lifecycle import InvalidReason, RunFailureReason
```

**`tests/runtime/test_lifecycle_structs.py`**, line 27. Old:

```python
from substrate.encoding import InvalidReason, canonical_bytes
```

New:

```python
from substrate.encoding import canonical_bytes
```

**`tests/runtime/test_runtime_liveness.py`**, line 26. Old:

```python
from substrate.runtime.lifecycle_events import RunFailureReason
```

New:

```python
from substrate.event.lifecycle import RunFailureReason
```

### Content assertions

- `sh -c '! grep -n "lifecycle_events\|encoding import InvalidReason" tests/runtime/test_lifecycle_structs.py tests/runtime/test_runtime_liveness.py'`
- `sh -c '! git grep -n "runtime.lifecycle_events\|import lifecycle_events" -- tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_lifecycle_structs.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_lifecycle_structs.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_lifecycle_structs.py tests/runtime/test_runtime_liveness.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the tests import from the part that owns the events, `from substrate.event import lifecycle`.

## done criteria

No file of `tests/`, `research/` or `scripts/` names the old path.

## notes

The second assertion needs cards 003, 005 and 006 built, as the order in the deck has them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
