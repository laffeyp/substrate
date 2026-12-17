# Sprint 141 — `RouteId` moves from `names.py` into `route.py`

```yaml
---
id: 141
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `0aaa53d0`, whose `src/` is that of `2f3fb7fc`, as cards 004, 139 and 140 leave `src/substrate/names.py` and cards 016 and 034 leave `src/substrate/route.py`.

## scope

Move the NewType `RouteId` from `src/substrate/names.py` into `src/substrate/route.py`, the module of the part it names: `Route.id` returns a `RouteId`, and no other module uses it. The property to check: `substrate.route` defines `RouteId`, `substrate.names` does not, and `Route.id` derives the same ids.

## prerequisites

- 016, 034 (`route.py` has the import and docstring quoted below)
- 140 (`names.py` is the 21-line file it leaves)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/names.py` (21 lines)
- `src/substrate/route.py` (50 lines after card 034)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `Slot` and `Route` are not changed.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/names.py`
- `src/substrate/route.py`

### Steps

1. In `src/substrate/names.py`, delete line 8:

```python
RouteId = _NewType("RouteId", str)
```

   The file is then 20 lines.
2. In `src/substrate/route.py`, change two import lines.

   Old:

```python
from typing import Any
```

   New:

```python
from typing import Any, NewType
```

   Old:

```python
from .names import RouteId, kebab
```

   New:

```python
from .names import kebab
```

3. In the same file, directly above the first `@dataclass(frozen=True)`, the one above `class Slot[S]:`, put this line, followed by two blank lines:

```python
RouteId = NewType("RouteId", str)
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/names.py src/substrate/route.py`.

### Content assertions

- `sh -c "! grep -q 'RouteId' src/substrate/names.py"` returns 0.
- `test "$(wc -l < src/substrate/names.py)" -eq 20` returns 0.
- `grep -c '^RouteId = NewType("RouteId", str)$' src/substrate/route.py` prints `1`.
- `grep -c '^from .names import kebab$' src/substrate/route.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.names as n, substrate.route as r; assert not hasattr(n, 'RouteId') and r.RouteId('x') == 'x'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/names.py src/substrate/route.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/names.py src/substrate/route.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/names.py src/substrate/route.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_routes.py tests/kernel/test_typed_topology.py tests/test_public_api.py -q`

## observation contract

- No record changes by design: every Route id is derived by the same code. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`route.py` defines `RouteId`, `names.py` does not, and every command above returns 0.

## notes

- Gap C of the review. `git grep -nw RouteId -- '*.py'` at `0aaa53d0` finds it in `src/substrate/route.py` (lines 14, 45, 51) and in `names.py`, nowhere else.
- `route.py` was a single module before pass 1, so its home exists from the start; the card runs here, after 140, because each of 139–141 removes one line of `names.py` and quotes the file as the one before it leaves it.
- After this card `names.py` holds `ViewName`, `InstanceId`, `ContentHash`, `CanonicalValue`, `kebab` and `_wire_kind`. `ViewName` is the planned chain 142–155 ("Review corrections").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
