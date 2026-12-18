# Sprint 025 — `runtime/run_start.py` and `runtime/trigger_firing.py` leave `_support`

```yaml
---
id: 025
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002, 003, 008 and 009 leave it.

## scope

Change the four imports in `src/substrate/runtime/run_start.py` and the three in `src/substrate/runtime/trigger_firing.py` that name `substrate._support`, so each names the module that now defines the thing. The property to check: neither file contains `_support`.

## prerequisites

- 001, 002, 003
- 008 (`ViewShape` in `substrate.view.definition`), 009 (`TriggerContext` in `substrate.trigger.context`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/run_start.py` (118 lines)
- `src/substrate/runtime/trigger_firing.py` (177 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. NOTE 5 (`trigger_firing.py`, lines 27–35, nine comment lines) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/trigger_firing.py`

### Steps

1. In `src/substrate/runtime/run_start.py`, change lines 14, 16, 17 and 28. Line 15 (`from ..event import Event`), the seven names and the `)` of the import that opens at line 17, and lines 26, 27 and 29 stay.

   Old line 14, new line 14:

```python
from .._support.limits import INITIAL_TRIGGER_ID
```
```python
from ..limits import INITIAL_TRIGGER_ID
```

   Old lines 16–17, new lines 16–17:

```python
from .._support.errors import describe_error
from .._support.kinds import (
```
```python
from ..exceptions import describe_error
from ..event import (
```

   Old line 28, new line 28:

```python
from .._support.contracts import ViewShape
```
```python
from ..view.definition import ViewShape
```

2. In `src/substrate/runtime/trigger_firing.py`, change lines 13, 15 and 17.

   Old lines 13–17:

```python
from .._support.kinds import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from ..event import Event
from .._support.errors import describe_error
from .producer_input import producer_input
from .._support.contracts import TriggerContext
```

   New lines 13–17:

```python
from ..event import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from ..event import Event
from ..exceptions import describe_error
from .producer_input import producer_input
from ..trigger.context import TriggerContext
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/run_start.py src/substrate/runtime/trigger_firing.py"` returns 0.
- `grep -c '^from ..view.definition import ViewShape$' src/substrate/runtime/run_start.py` prints `1`.
- `grep -c '^from ..trigger.context import TriggerContext$' src/substrate/runtime/trigger_firing.py` prints `1`.
- `grep -c '^# NOTE:' src/substrate/runtime/trigger_firing.py` prints `1`.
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

Neither file names `_support`, and every command above returns 0.

## notes

- At module level, `substrate.view.definition` (after 008 and 019) imports `collections.abc`, `dataclasses`, `typing`, `from ..names import ViewName` and `from ..event import Event, Subscription`; `substrate.trigger.context` (after 009) imports `collections.abc`, `dataclasses`, `typing`, `msgspec` and `from ..event import Event, ProducerRef`. Neither import can reach back into `substrate.runtime`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
