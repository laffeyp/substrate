# Sprint 110 — `embedded.py` and `bus.py` import Producer and the Trigger's context by package path

```yaml
---
id: 110
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 028, 049, 051 and 052 leave it.

## scope

Change the one import in `src/substrate/embedded.py` that names `substrate.producer.definition` and the one import in `src/substrate/bus.py` that names `substrate.trigger.context`, so they name `substrate.producer` and `substrate.trigger`. The property to check: neither file names a `definition` or `context` module of a part package.

## prerequisites

- 049 (`src/substrate/embedded.py` exists), 051 (`Producer` is defined in `substrate.producer`)
- 028 (`bus.py` imports `TriggerContext` from `.trigger.context`), 052 (`TriggerContext` is defined in `substrate.trigger`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/embedded.py`
- `src/substrate/bus.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file. NOTE 13 in `embedded.py` and NOTE 1 in `bus.py` stay word for word where they are.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/embedded.py`
- `src/substrate/bus.py`

### Steps

1. In `src/substrate/embedded.py`:

   Old:

```python
from .producer.definition import Producer
```

   New:

```python
from .producer import Producer
```

2. In `src/substrate/bus.py`:

   Old:

```python
from .trigger.context import TriggerContext
```

   New:

```python
from .trigger import TriggerContext
```

### Content assertions

- `grep -c '^from .producer import Producer$' src/substrate/embedded.py` prints `1`.
- `grep -c '^from .trigger import TriggerContext$' src/substrate/bus.py` prints `1`.
- `sh -c "! grep -qE '(producer|trigger|view|predicate)\.(definition|context|standard)' src/substrate/embedded.py src/substrate/bus.py"` returns 0.
- `grep -c '^# NOTE: This seems like an idea' src/substrate/embedded.py` prints `1`.
- `grep -c '^# NOTE: Here the ideas, while functional, still seem to be confused' src/substrate/bus.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/kernel/test_runtime.py tests/kernel/test_routes.py tests/kernel/test_subscription_index.py tests/kernel/test_robustness_failures.py tests/kernel/test_errors_name_the_value.py tests/kernel/test_typed_topology.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; the Bus appends the same frames.

## done criteria

`embedded.py` imports `Producer` from `substrate.producer`, `bus.py` imports `TriggerContext` from `substrate.trigger`, and every command above returns 0.

## notes

- `bus.py` now imports `substrate.trigger` at module level. That package imports `substrate.encoding`, `substrate.names`, `substrate.event` and `substrate.producer` (sprints 053, 109); none imports `bus` or `substrate.runtime`, so the Bus and the runtime still load in either order.
- `TriggerContext` is not in `substrate.trigger.__all__`; it is a class that module defines, so the import resolves at run time and under `mypy --strict`.
- `tests/kernel/test_errors_name_the_value.py:95` scans `bus.py` by path; the path does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
