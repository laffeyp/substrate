# Sprint 028 — `bus.py` leaves `_support`

```yaml
---
id: 028
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002, 005 and 009 leave it.

## scope

Change the five imports in `src/substrate/bus.py` that name `substrate._support`, so they name `substrate.event`, `substrate.encoding`, `substrate.exceptions` and `substrate.trigger.context`. The property to check: the file no longer contains `_support`.

## prerequisites

- 001, 002, 005
- 009 (`TriggerContext` in `substrate.trigger.context`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/bus.py` (299 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/bus.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the five import lines below change. NOTE 1 (lines 68–73, six comment lines above `class Bus`) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus.py`

### Steps

1. Change line 38, the first line of an eleven-line import; its nine names and its `)` stay.

   Old:

```python
from ._support.kinds import (
```

   New:

```python
from .event import (
```

2. Change lines 49–51.

   Old:

```python
from ._support.encoding import content_hash
from ._support.errors import ReentrantAppendError, describe_error
from ._support.contracts import TriggerContext
```

   New:

```python
from .encoding import content_hash
from .exceptions import ReentrantAppendError, describe_error
from .trigger.context import TriggerContext
```

3. Change line 54.

   Old:

```python
from ._support.kinds import RunPhase
```

   New:

```python
from .event import RunPhase
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/bus.py"` returns 0.
- `grep -c '^from .event import' src/substrate/bus.py` prints `3`.
- `grep -c '^from .trigger.context import TriggerContext$' src/substrate/bus.py` prints `1`.
- `grep -c '^# NOTE: Here the ideas, while functional, still seem to be confused' src/substrate/bus.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_routes.py tests/kernel/test_subscription_index.py tests/kernel/test_robustness_failures.py tests/kernel/test_errors_name_the_value.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; the Bus appends the same frames.

## done criteria

`bus.py` does not name `_support`, and every command above returns 0.

## notes

- `bus.py` then has three imports from `.event`: the kinds (line 38), `Event`, `ProducerRef` and `build_envelope` (line 53), and `RunPhase` (line 54).
- `tests/kernel/test_errors_name_the_value.py:95` scans `bus.py` by path; the path does not change.
- The Bus is exercised by all 17 conformance checks; the conformance command is in the list for that reason.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
