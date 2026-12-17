# Sprint 016 — `route.py` imports `names` from its new place

```yaml
---
id: 016
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprint 004 leaves it.

## scope

Change the one import in `src/substrate/route.py` that names `substrate._support` so it names `substrate.names`. The property to check: the file no longer contains `_support`, and `Route.id` and `Slot.wire_name` give the same strings.

## prerequisites

- 004 (`src/substrate/names.py` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/route.py` (51 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/route.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only line 14 changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route.py`

### Steps

1. Change line 14.

   Old:

```python
from ._support.names import RouteId, kebab
```

   New:

```python
from .names import RouteId, kebab
```

### Content assertions

- `grep -c '^from .names import RouteId, kebab$' src/substrate/route.py` prints `1`.
- `sh -c "! grep -q '_support' src/substrate/route.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from msgspec import Struct; from substrate import Route, Slot
class Tick(Struct, frozen=True): n: int
assert Route(on=Tick, into=Slot(int), transform=lambda e: e.n).id == 'int-on-tick'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_routes.py tests/kernel/test_typed_topology.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`route.py` imports `RouteId` and `kebab` from `substrate.names`, and every command above returns 0.

## notes

- One of the importers of `_support.names` listed in the inventory. `substrate.route` and `substrate.names` are both in the bottom layer of the import contract after sprint 014; before it `substrate.names` is unlisted, and the contract constrains only listed modules, so this card does not depend on 014.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
