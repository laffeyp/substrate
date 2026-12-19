---
id: 142
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 142 — `runtime/run_start.py` and `runtime/run_finalisation.py` go

## scope

The two modules are removed. `topology/run_start.py` opens a run and `termination/terminator.py` ends one, and nothing imports the old two.

## prerequisites

- 136 (removes the old `Runtime`, the last importer of `run_start.py`)
- 161 (removes `run_terminator.py`, the last importer of `run_finalisation.py`)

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

- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/run_finalisation.py`

### Edits

`git rm src/substrate/runtime/run_start.py src/substrate/runtime/run_finalisation.py`

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 161 leaves it. Old:

```
    producer_input.py
    run_finalisation.py
    run_result.py
    run_start.py
    subscription_index.py
```

New:

```
    producer_input.py
    run_result.py
    subscription_index.py
```

### Content assertions

- `sh -c '! git grep -nE "runtime[./]run_start|run_finalisation" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_runtime.py tests/runtime/test_resume.py tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None; the card removes code that does not run.

## rules

- 11: code nobody uses is deleted.

## done criteria

Neither file exists, and the tree of the form says so.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files go, one concept.
