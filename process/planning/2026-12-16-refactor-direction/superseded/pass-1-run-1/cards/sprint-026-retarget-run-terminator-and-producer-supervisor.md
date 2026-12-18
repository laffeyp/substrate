# Sprint 026 — `runtime/run_terminator.py` and `runtime/producer_supervisor.py` leave `_support`

```yaml
---
id: 026
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001 and 002 leave it.

## scope

Change the one import in `src/substrate/runtime/run_terminator.py` and the two in `src/substrate/runtime/producer_supervisor.py` that name `substrate._support`, so they name `substrate.event` and `substrate.exceptions`. The property to check: neither file contains `_support`.

## prerequisites

- 001, 002

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/run_terminator.py` (108 lines)
- `src/substrate/runtime/producer_supervisor.py` (220 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `class _EventCapExceeded` stays in `producer_supervisor.py`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/producer_supervisor.py`

### Steps

1. In `src/substrate/runtime/run_terminator.py`, change line 21, the first line of a six-line import; its four names and its `)` stay.

   Old:

```python
from .._support.kinds import (
```

   New:

```python
from ..event import (
```

2. In `src/substrate/runtime/producer_supervisor.py`, change line 27, the first line of a seven-line import, and line 34.

   Old line 27, new line 27:

```python
from .._support.kinds import (
```
```python
from ..event import (
```

   Old line 34, new line 34:

```python
from .._support.errors import describe_error
```
```python
from ..exceptions import describe_error
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/run_terminator.py src/substrate/runtime/producer_supervisor.py"` returns 0.
- `grep -c '^from ..event import' src/substrate/runtime/run_terminator.py` prints `2`.
- `grep -c '^from ..exceptions import describe_error$' src/substrate/runtime/producer_supervisor.py` prints `1`.
- `grep -c '^class _EventCapExceeded(Exception):$' src/substrate/runtime/producer_supervisor.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_terminator.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_terminator.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_terminator.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_budget.py tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_producer.py tests/kernel/test_cancel_others.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_liveness.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- `run_terminator.py` then has two imports from `..event`: `Event` at line 20 and the kinds at line 21.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
