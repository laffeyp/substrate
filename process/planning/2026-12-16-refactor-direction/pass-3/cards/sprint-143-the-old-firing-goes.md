---
id: 143
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 143 — `runtime/trigger_firing.py` and `runtime/producer_input.py` go

## scope

The two modules are removed. `trigger/firing.py` and `producer/start.py` do their work, and nothing else imports them.

## prerequisites

- 137, 139 (remove the importers of `trigger_firing.py`)
- 142 (removes `run_start.py`, the other importer of `producer_input.py`)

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

- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/runtime/producer_input.py`

### Edits

`git rm src/substrate/runtime/trigger_firing.py src/substrate/runtime/producer_input.py`

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 142 leaves it. Old:

```
    payload_resolution.py
    producer_input.py
    run_result.py
    subscription_index.py
    trigger_firing.py
```

New:

```
    payload_resolution.py
    run_result.py
    subscription_index.py
```

### Content assertions

- `sh -c '! git grep -nE "runtime[./]trigger_firing|runtime[./]producer_input|from \.(trigger_firing|producer_input)" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/runtime/test_runtime.py tests/runtime/test_input_isolation.py tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None; the card removes code that does not run.

## rules

- 11: code nobody uses is deleted.

## done criteria

Neither file exists, and the tree of the form says so.

## notes

The `NOTE` of `trigger_firing.py` is comment 5. Its first half is answered by `trigger/firing.py`, its second by `Topology.run()` in card 148.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files go, one concept.
