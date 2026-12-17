# Sprint 125 — `predicate/` becomes `predicate.py`

```yaml
---
id: 125
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `93d58d4c` as sprints 048, 109 and 122 leave it.

## scope

Move `src/substrate/predicate/__init__.py`, the one file left in its folder, to `src/substrate/predicate.py`, so the Predicate part is a single module at the package root beside `event.py`, `bus.py` and `route.py`. The module path `substrate.predicate` does not change. The property to check: `substrate.predicate` is a module and not a package, the folder is gone, and `Predicate` and `completed` are the objects `substrate` exports.

## prerequisites

- 048, 109 (the file holds the code and the three import lines quoted below)
- 122 (`predicate/definition.py` is gone, so `__init__.py` is the folder's only file)
- 121 (`tests/kernel/test_typed_topology.py` imports `substrate.predicate`, not a module inside it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/predicate/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the three import lines below change. The description, NOTE 10 (four comment lines above `type Predicate[E]`), the alias, `completed` and `__all__` are carried unchanged.
- `from .trigger import Ctx` stays a module-level import (deck, Settled 11).
- `pyproject.toml` is not changed: it names `substrate.predicate`, which is the module's path before and after.
- No file other than the one moved changes.

## artifact contract

### Files created

- `src/substrate/predicate.py`

### Files modified

- `src/substrate/predicate/__init__.py` (moved away; the folder goes)

### Steps

1. `git mv src/substrate/predicate/__init__.py src/substrate/predicate.py`.
2. In `src/substrate/predicate.py`, three imports lose one dot: the file is one folder higher.

   Old:

```python
from ..event import PRODUCER_COMPLETED
from ..trigger import Ctx

if TYPE_CHECKING:
    from ..producer import Producer
```

   New:

```python
from .event import PRODUCER_COMPLETED
from .trigger import Ctx

if TYPE_CHECKING:
    from .producer import Producer
```

3. Git no longer tracks anything in `src/substrate/predicate/`; if the folder is still on disk it holds only an untracked `__pycache__`. Run `sh -c 'd=src/substrate/predicate; if [ -d "$d" ]; then rm -rf "$d/__pycache__" && rmdir "$d"; fi'`. It returns 0 when the folder is absent or has been removed. `rmdir` refuses a folder that holds anything else; if it refuses, stop and report what the folder holds.

### Content assertions

- `test -f src/substrate/predicate.py` returns 0.
- `test ! -e src/substrate/predicate` returns 0.
- `sh -c "! grep -q 'from \.\.' src/substrate/predicate.py"` returns 0.
- `grep -c '^# NOTE: This seems a little odd to me here' src/substrate/predicate.py` prints `1`.
- `grep -c '^type Predicate\[E\] = Callable\[\[Ctx\[E\]\], bool\]$' src/substrate/predicate.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.predicate as p, substrate.trigger as t; assert p.__file__.endswith('substrate/predicate.py') and not hasattr(p, '__path__'); assert substrate.Predicate is p.Predicate is t.Predicate and substrate.completed is p.completed; assert p.__all__ == ['Predicate', 'completed']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py tests/test_installed_public_examples.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`src/substrate/predicate.py` holds the Predicate under NOTE 10, the folder `predicate/` is gone, and every command above returns 0.

## notes

- Inventory instance P1; the plan's layout, "one per part at the package root". `git mv` keeps the history that sprint 048 carried from `predicate/definition.py`.
- No path collides: `src/substrate/` holds no `predicate.py` before the move, and after step 3 no folder of that name.
- Every importer already reads `substrate.predicate` (sprints 054–114); a module and a package answer the same import.
- `tests/test_installed_public_examples.py` builds and installs the wheel, which must carry `predicate.py` in place of the folder.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file moved, one concept.
