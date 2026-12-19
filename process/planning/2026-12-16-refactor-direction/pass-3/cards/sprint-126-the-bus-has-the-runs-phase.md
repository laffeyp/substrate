---
id: 126
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 126 — the phase and the status of a run have their module in the Bus

## scope

`bus/phase.py` is created and holds `RunStatus` and `RunPhase`, as `runtime/run_result.py` has them. The old definitions stay until card 146, because the old Bus and the old Runtime compare members of their own copy.

## prerequisites

- 122 (adds a line to the form's tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the Bus–Runtime coupling
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/run_result.py`
- `src/substrate/bus/bus.py`

## signal contract

### Emits

- none — no run uses the module until card 134

### Consumes

- the files under `context_files`

### Invariants

- The members and their strings are those of `runtime/run_result.py`.

## artifact contract

### Files created

- `src/substrate/bus/phase.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/bus/phase.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The phase a run is in while it writes to its Bus, and the status its record shows."""

from __future__ import annotations

from enum import StrEnum


class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunPhase(StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 122 leaves it. Old:

```
    dispatch.py
    exceptions.py
  view/
```

New:

```
    dispatch.py
    exceptions.py
    phase.py
  view/
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.runtime import run_result as old; from substrate.bus import phase as new; raise SystemExit(list(map(str, old.RunPhase)) != list(map(str, new.RunPhase)) or list(map(str, old.RunStatus)) != list(map(str, new.RunStatus)))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/phase.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/phase.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; no code uses the module yet.

## rules

- 11: the Bus owns the run's phase, so the phase is in the Bus's package.
- 12: the two classes move by parallel change; card 146 removes the first copy.

## done criteria

`substrate.bus.phase` has both classes with the same members.

## notes

`runtime/run_result.py` cannot import them from here yet. The old `bus/bus.py` imports `RunPhase` from that module, so an import that began at `run_result.py` would come back to it before `RunPhase` was defined. Card 137 replaces `bus/bus.py`, and card 146 makes the old path give these classes. The new run uses only these, and the old only its own, so no `is` compares one copy with the other.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and one line of the form, one concept.
