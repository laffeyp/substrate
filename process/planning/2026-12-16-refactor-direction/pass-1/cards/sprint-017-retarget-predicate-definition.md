# Sprint 017 — `predicate/definition.py` imports the kind vocabulary from `event`

```yaml
---
id: 017
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprint 002 leaves it.

## scope

Change the one import in `src/substrate/predicate/definition.py` that names `substrate._support` so it names `substrate.event`. The property to check: the file no longer contains `_support`, and it still imports first and alone.

## prerequisites

- 002 (`PRODUCER_COMPLETED` is defined in `substrate.event`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/definition.py` (40 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/predicate/definition.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only line 15 changes. NOTE 10 (lines 22–25) stays word for word where it is.
- `from ..trigger.context import Ctx` (line 16) stays a module-level import: `tests/kernel/test_typed_topology.py:93` evaluates `Predicate.__value__` and requires `Ctx`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py`

### Steps

1. Change line 15.

   Old:

```python
from .._support.kinds import PRODUCER_COMPLETED
```

   New:

```python
from ..event import PRODUCER_COMPLETED
```

### Content assertions

- `grep -c '^from ..event import PRODUCER_COMPLETED$' src/substrate/predicate/definition.py` prints `1`.
- `sh -c "! grep -q '_support' src/substrate/predicate/definition.py"` returns 0.
- `grep -c '^# NOTE:' src/substrate/predicate/definition.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_cancel_others.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`predicate/definition.py` imports `PRODUCER_COMPLETED` from `substrate.event`, and every command above returns 0.

## notes

- `tests/kernel/test_typed_topology.py` imports `substrate.predicate.definition` first, four times under a `substrate` package whose `__init__.py` has not run. `substrate.event` imports nothing from the package, so that order still works.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
