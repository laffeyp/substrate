---
id: 161
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 161 — `runtime/run_terminator.py` and `runtime/producer_supervisor.py` go

## scope

The two modules are removed. `termination/terminator.py` and `producer/supervisor.py` do their work, and since card 136 nothing imports the old two.

## prerequisites

- 135 (moves the test that imported `producer_supervisor.py`)
- 136 (removes their last importer, the old `Runtime`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No run uses either module.

## artifact contract

### Files created

- none

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two lines of the tree

### Files removed

- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/producer_supervisor.py`

### Edits

`git rm src/substrate/runtime/run_terminator.py src/substrate/runtime/producer_supervisor.py`

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    producer_input.py
    producer_supervisor.py
    run_finalisation.py
    run_result.py
    run_start.py
    run_terminator.py
    subscription_index.py
```

New:

```
    producer_input.py
    run_finalisation.py
    run_result.py
    run_start.py
    subscription_index.py
```

### Content assertions

- `sh -c '! git grep -nE "run_terminator|producer_supervisor" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/termination tests/runtime/test_budget_wall_seconds.py tests/runtime/test_runtime.py tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None; the card removes code that does not run.

## rules

- 11: code nobody uses is deleted.

## done criteria

Neither file exists, and the tree of the form says so.

## notes

It is built after card 136 and before card 137: `producer_supervisor.py` takes the old `Bus` as a type, so the old `Bus` goes after it. The two go together because `run_terminator.py` names `ProducerSupervisor` as a type.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files go, one concept.
