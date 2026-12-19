---
id: 136
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 136 — every run uses the new machinery

## scope

`runtime/execution.py` defines nothing and gives `Runtime` from `topology/runtime.py`, so every run reads the Topology's parts. The old Bus, terminator and supervisor, which only the old `Runtime` used, stay unused until cards 161 and 137.

## prerequisites

- 134 (creates the new `Runtime`)
- 135 (moves `producer/embedded.py` off `Registrable`)
- 159 (frees the old Bus and terminator from the class `Runtime`)
- 160 (types the current run by what is read of it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the rows of the Bus
- `src/substrate/runtime/execution.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/testing_support/runtime_faults.py`

## signal contract

### Emits

- every lifecycle kind, as before; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- The run records match event for event; `tests/fixtures/characterization/` does not change.
- `from substrate.runtime.execution import BUDGET_US, HYSTERESIS_K, Runtime` keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/execution.py`

### Edits

**`src/substrate/runtime/execution.py`**, from line 3 to the end of the file. Old: every line from

```python
"""The Runtime opens the record of one run, builds its Bus and Producer supervisor, and runs it."""
```

to the last line,

```python
        bus.inbox.put_nowait(emission)
```

New:

```python
"""The old path of `topology/runtime.py`, deprecated and kept for the modules that import it."""

from ..topology.runtime import BUDGET_US, HYSTERESIS_K, Runtime

__all__ = ["BUDGET_US", "HYSTERESIS_K", "Runtime"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.runtime import execution as old; from substrate.topology import runtime as new; raise SystemExit(old.Runtime is not new.Runtime)"`
### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/producer tests/bus tests/trigger tests/termination tests/topology tests/route tests/record tests/topologies tests/examples tests/conformance tests/cli tests/test_structure.py tests/test_public_api.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

### Expected runtime signals

- Each pinned stream of `tests/runtime/test_failure_frames.py` and `tests/runtime/test_resume.py`, and each committed record that `scripts/diff_regenerated_records.py` runs again, is the same, event for event.

## rules

- 12: one `Runtime`, where there were two since card 134.

## done criteria

Every run goes through `topology/runtime.py`.

## notes

This is the card that runs the new code against the whole behavior of the old, so it runs the wide set of tests and the comparison of records. It changes one file, so a run that differs is put back by putting back that file.

The old `Runtime` goes first and alone. Until card 159 the old Bus and the old terminator took it as a type and read its private fields, so `mypy`, which the commit hook runs, would have refused a new class under that name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
