# Sprint 113 — `runtime/run_start.py` and `runtime/trigger_firing.py` import the parts by package path

```yaml
---
id: 113
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 025, 038, 046 and 052 leave it.

## scope

Change the one import in `src/substrate/runtime/run_start.py` that names `substrate.view.definition` and the one import in `src/substrate/runtime/trigger_firing.py` that names `substrate.trigger.context`, so they name `substrate.view` and `substrate.trigger`. The property to check: neither file names `view.definition` or `trigger.context`.

## prerequisites

- 025 (both import lines are as that card leaves them)
- 046 (`ViewShape` in `substrate.view`), 052 (`TriggerContext` in `substrate.trigger`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/trigger_firing.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file. NOTE 5 (the nine comment lines above `class Firing`) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/trigger_firing.py`

### Steps

1. In `src/substrate/runtime/run_start.py`:

   Old:

```python
from ..view.definition import ViewShape
```

   New:

```python
from ..view import ViewShape
```

2. In `src/substrate/runtime/trigger_firing.py`:

   Old:

```python
from ..trigger.context import TriggerContext
```

   New:

```python
from ..trigger import TriggerContext
```

### Content assertions

- `sh -c "! grep -qE '(producer|trigger|view|predicate)\.(definition|context|standard)' src/substrate/runtime/run_start.py src/substrate/runtime/trigger_firing.py"` returns 0.
- `grep -c '^from ..view import ViewShape$' src/substrate/runtime/run_start.py` prints `1`.
- `grep -c '^from ..trigger import' src/substrate/runtime/trigger_firing.py` prints `2`.
- `grep -c '^# NOTE: I think this is another example of the confusion of core concepts' src/substrate/runtime/trigger_firing.py` prints `1`.
- `grep -c '^# BUT: Do we even need the notion of Runtime' src/substrate/runtime/trigger_firing.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_start.py src/substrate/runtime/trigger_firing.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_start.py src/substrate/runtime/trigger_firing.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_start.py src/substrate/runtime/trigger_firing.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_resume.py tests/kernel/test_runtime.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_typed_topology.py -q`

## observation contract

- No record changes by design; the opening frames and every `TriggerFired` are built by the same code. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`run_start.py` imports `ViewShape` from `substrate.view`, `trigger_firing.py` imports `TriggerContext` from `substrate.trigger`, and every command above returns 0.

## notes

- `trigger_firing.py` then has two imports from `..trigger`: `TriggerContext`, and `Logical` two lines below. They are left as two statements so the change is one line.
- `substrate.view` and `substrate.trigger` import nothing from `substrate.runtime` or `bus`, so neither import can reach back into the runtime.
- After this card and sprint 114 no file of the chunk imports a `definition`, `standard` or `context` module of the four part packages, except `producer/failure.py`, which sprint 115 removes, and `_support/contracts.py`, which sprint 120 removes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
