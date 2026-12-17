# Sprint 127 — `view/` becomes `view.py`

```yaml
---
id: 127
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `93d58d4c` as sprints 046, 047, 123 and 124 leave it.

## scope

Move `src/substrate/view/__init__.py`, the one file left in its folder, to `src/substrate/view.py`, so the View part is a single module at the package root. The module path `substrate.view` does not change. The property to check: `substrate.view` is a module and not a package, the folder is gone, and `View` and the standard Views are the objects `substrate` exports.

## prerequisites

- 046, 047 (the file holds `View`, `ViewShape`, the standard Views and the two import lines quoted below)
- 123, 124 (`view/definition.py` and `view/standard.py` are gone, so `__init__.py` is the folder's only file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/view/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change. The description, NOTE 9 (two comment lines above `class View`), the seven classes, `kind_buffer` and `__all__` are carried unchanged.
- `pyproject.toml` is not changed: it names `substrate.view`, which is the module's path before and after.
- No file other than the one moved changes.

## artifact contract

### Files created

- `src/substrate/view.py`

### Files modified

- `src/substrate/view/__init__.py` (moved away; the folder goes)

### Steps

1. `git mv src/substrate/view/__init__.py src/substrate/view.py`.
2. In `src/substrate/view.py`, two imports lose one dot: the file is one folder higher. The six names and the `)` of the second import stay.

   Old:

```python
from ..names import ViewName, kebab
from ..event import (
```

   New:

```python
from .names import ViewName, kebab
from .event import (
```

3. Git no longer tracks anything in `src/substrate/view/`; if the folder is still on disk it holds only an untracked `__pycache__`. Run `sh -c 'd=src/substrate/view; if [ -d "$d" ]; then rm -rf "$d/__pycache__" && rmdir "$d"; fi'`. It returns 0 when the folder is absent or has been removed. `rmdir` refuses a folder that holds anything else; if it refuses, stop and report what the folder holds.

### Content assertions

- `test -f src/substrate/view.py` returns 0.
- `test ! -e src/substrate/view` returns 0.
- `sh -c "! grep -q 'from \.\.' src/substrate/view.py"` returns 0.
- `grep -c '^# NOTE: To me, the view is connected to a bus always' src/substrate/view.py` prints `1`.
- `grep -c '^class ' src/substrate/view.py` prints `7`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v; assert v.__file__.endswith('substrate/view.py') and not hasattr(v, '__path__'); assert v.__all__ == ['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert all(getattr(substrate, n) is getattr(v, n) for n in v.__all__); assert isinstance(v.KindCount('X'), v.ViewShape)"` returns 0.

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

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; `kind_buffer` derives its view name from the same `kebab`.

## done criteria

`src/substrate/view.py` holds View, its shape and the standard Views under NOTE 9, the folder `view/` is gone, and every command above returns 0.

## notes

- Inventory instance P2; the plan's layout, "one per part at the package root". `git mv` keeps the history that sprint 046 carried from `view/definition.py`.
- No path collides: `src/substrate/` holds no `view.py` before the move, and after step 3 no folder of that name.
- Every importer already reads `substrate.view` (sprints 054–114).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file moved, one concept.
