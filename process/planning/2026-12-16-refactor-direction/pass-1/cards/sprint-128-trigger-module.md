# Sprint 128 — `trigger/` becomes `trigger.py`

```yaml
---
id: 128
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `93d58d4c` as sprints 052, 053, 109, 122 and 123 leave it.

## scope

Move `src/substrate/trigger/__init__.py`, the one file left in its folder, to `src/substrate/trigger.py`, so the Trigger part is a single module at the package root. The module path `substrate.trigger`, which substrate-ui imports, does not change. The property to check: `substrate.trigger` is a module and not a package, the folder is gone, its `__all__` is the same eleven names, and `Predicate` still resolves on first use.

## prerequisites

- 052, 053, 109 (the file holds the code and the nine import lines quoted below)
- 122, 123 (`trigger/context.py` and `trigger/definition.py` are gone, so `__init__.py` is the folder's only file)
- 121 (`tests/kernel/test_typed_topology.py` imports `substrate.trigger` and `substrate.predicate`, and asserts no file path under `trigger/`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/trigger/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the nine import lines below change. The description, `__all__`, every class, `Cooldown`, `FiringPolicy` and the body of `__getattr__` are carried unchanged.
- The module does not import `substrate.predicate` at module level (deck, Settled 11).
- `pyproject.toml` is not changed: it names `substrate.trigger`, which is the module's path before and after.
- No file other than the one moved changes. No substrate-ui file changes.

## artifact contract

### Files created

- `src/substrate/trigger.py`

### Files modified

- `src/substrate/trigger/__init__.py` (moved away; the folder goes)

### Steps

1. `git mv src/substrate/trigger/__init__.py src/substrate/trigger.py`.
2. In `src/substrate/trigger.py`, nine imports lose one dot: the file is one folder higher. Seven are at the top of the file.

   Old:

```python
from ..encoding import canonical_bytes
from ..names import TriggerId, always, kebab
from ..event import Event, ProducerRef
from ..producer import Producer

if TYPE_CHECKING:
    from ..predicate import Predicate as Predicate
    from ..route import Slot
    from ..view import View, ViewShape
```

   New:

```python
from .encoding import canonical_bytes
from .names import TriggerId, always, kebab
from .event import Event, ProducerRef
from .producer import Producer

if TYPE_CHECKING:
    from .predicate import Predicate as Predicate
    from .route import Slot
    from .view import View, ViewShape
```

   The eighth is inside `Ctx.__getitem__`.

   Old:

```python
        from ..route import Slot
```

   New:

```python
        from .route import Slot
```

   The ninth is inside `__getattr__`.

   Old:

```python
    from ..predicate import Predicate

    value: Any = Predicate
```

   New:

```python
    from .predicate import Predicate

    value: Any = Predicate
```

3. Git no longer tracks anything in `src/substrate/trigger/`; if the folder is still on disk it holds only an untracked `__pycache__`. Run `sh -c 'd=src/substrate/trigger; if [ -d "$d" ]; then rm -rf "$d/__pycache__" && rmdir "$d"; fi'`. It returns 0 when the folder is absent or has been removed. `rmdir` refuses a folder that holds anything else; if it refuses, stop and report what the folder holds.

### Content assertions

- `test -f src/substrate/trigger.py` returns 0.
- `test ! -e src/substrate/trigger` returns 0.
- `sh -c "! grep -q 'from \.\.' src/substrate/trigger.py"` returns 0.
- `grep -c 'from .predicate import Predicate' src/substrate/trigger.py` prints `2`.
- `grep -c '^class Trigger\[E, In\]:$' src/substrate/trigger.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.trigger as t, substrate.predicate as p; assert t.__file__.endswith('substrate/trigger.py') and not hasattr(t, '__path__'); assert t.__all__ == ['Trigger', 'Ctx', 'Predicate', 'Once', 'PerEvent', 'PerKey', 'WhileTrue', 'Logical', 'WallClock', 'Cooldown', 'FiringPolicy']; assert all(getattr(substrate, n) is getattr(t, n) for n in t.__all__ if n in substrate.__all__); assert t.Predicate is p.Predicate and t.TriggerContext"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; q = types.ModuleType('substrate'); q.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = q; import substrate.trigger as t; assert 'substrate.predicate' not in sys.modules; import substrate.predicate as p; assert t.Predicate is p.Predicate
try:
    t.missing_export
except AttributeError:
    pass
else:
    raise SystemExit(1)"` returns 0. (Under a bare `substrate` package: the Trigger module loads without the Predicate module, serves `Predicate` on first use, and refuses an unknown name.)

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

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q` returns 0, with the import-order test as sprint 121 leaves it.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`src/substrate/trigger.py` holds the Trigger, its context, policies and cooldowns, the folder `trigger/` is gone, the eleven names resolve as before, and every command above returns 0.

## notes

- Inventory instance P3; the plan's layout, "one per part at the package root"; deck, Settled 11 and 12. A module `__getattr__` (PEP 562) works in a plain module as it does in a package `__init__.py`.
- No path collides: `src/substrate/` holds no `trigger.py` before the move, and after step 3 no folder of that name.
- substrate-ui imports `substrate.trigger` in one place (inventory, concern 8); the path and the names it holds are unchanged.
- With this card the four part folders are gone and the chunk's layout is the one the deck gives for the end of pass 1, but for `_support/`, which sprint 129 removes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file moved, one concept.
