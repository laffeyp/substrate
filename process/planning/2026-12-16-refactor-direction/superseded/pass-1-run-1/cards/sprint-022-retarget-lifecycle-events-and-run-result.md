# Sprint 022 — `runtime/lifecycle_events.py` and `runtime/run_result.py` import the kind vocabulary from `event`

```yaml
---
id: 022
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprint 002 leaves it.

## scope

Change the one import in `src/substrate/runtime/lifecycle_events.py` and the one import in `src/substrate/runtime/run_result.py` that name `substrate._support.kinds`, so they name `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 002 (the kind vocabulary is in `substrate.event`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/lifecycle_events.py` (232 lines)
- `src/substrate/runtime/run_result.py` (36 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file. NOTE 12 (`lifecycle_events.py`, lines 43–44) stays word for word where it is.
- The path `substrate.runtime.lifecycle_events`, which substrate-ui imports, does not change, and no Struct in it changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/runtime/run_result.py`

### Steps

1. In `src/substrate/runtime/lifecycle_events.py`, change line 52, the first line of a 16-line import; its 14 names and its closing `)` stay.

   Old:

```python
from .._support.kinds import (
```

   New:

```python
from ..event import (
```

2. In `src/substrate/runtime/run_result.py`, change line 13.

   Old:

```python
from .._support.kinds import RunStatus
```

   New:

```python
from ..event import RunStatus
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/lifecycle_events.py src/substrate/runtime/run_result.py"` returns 0.
- `grep -c '^from ..event import' src/substrate/runtime/lifecycle_events.py` prints `2`.
- `grep -c '^from ..event import RunStatus$' src/substrate/runtime/run_result.py` prints `1`.
- `grep -c '^# NOTE:' src/substrate/runtime/lifecycle_events.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/lifecycle_events.py src/substrate/runtime/run_result.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/lifecycle_events.py src/substrate/runtime/run_result.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/lifecycle_events.py src/substrate/runtime/run_result.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_vocabulary_parity.py tests/record/test_topology_manifest.py tests/kernel/test_runtime.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- `lifecycle_events.py` then has two imports from `..event`: the kinds, and `ProducerRef` at line 68. They are left as two statements so the change is one line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
