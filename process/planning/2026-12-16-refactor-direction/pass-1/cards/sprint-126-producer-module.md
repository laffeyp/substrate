# Sprint 126 — `producer/` becomes `producer.py`

```yaml
---
id: 126
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `93d58d4c` as sprints 051, 115, 116 and 124 leave it.

## scope

Move `src/substrate/producer/__init__.py`, the one file left in its folder, to `src/substrate/producer.py`, so the Producer part is a single module at the package root. The module path `substrate.producer` does not change. The property to check: `substrate.producer` is a module and not a package, the folder is gone, and `Producer` and `on_failure` are the objects `substrate` exports.

## prerequisites

- 051 (the file holds the code and the three import lines quoted below)
- 115, 116, 124 (`producer/failure.py`, `producer/embedded.py` and `producer/definition.py` are gone, so `__init__.py` is the folder's only file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the three import lines below change. The description, the classes, NOTE 14 (three comment lines above `def on_failure(`), `on_failure` and `__all__` are carried unchanged.
- `pyproject.toml` is not changed: it names `substrate.producer`, which is the module's path before and after.
- No file other than the one moved changes.

## artifact contract

### Files created

- `src/substrate/producer.py`

### Files modified

- `src/substrate/producer/__init__.py` (moved away; the folder goes)

### Steps

1. `git mv src/substrate/producer/__init__.py src/substrate/producer.py`.
2. In `src/substrate/producer.py`, three imports lose one dot: the file is one folder higher.

   Old:

```python
from ..names import ProducerKind, kebab
from ..event import Event

if TYPE_CHECKING:
    from ..topology.registration import Budget
```

   New:

```python
from .names import ProducerKind, kebab
from .event import Event

if TYPE_CHECKING:
    from .topology.registration import Budget
```

3. Git no longer tracks anything in `src/substrate/producer/`; if the folder is still on disk it holds only an untracked `__pycache__`. Run `sh -c 'd=src/substrate/producer; if [ -d "$d" ]; then rm -rf "$d/__pycache__" && rmdir "$d"; fi'`. It returns 0 when the folder is absent or has been removed. `rmdir` refuses a folder that holds anything else; if it refuses, stop and report what the folder holds.

### Content assertions

- `test -f src/substrate/producer.py` returns 0.
- `test ! -e src/substrate/producer` returns 0.
- `sh -c "! grep -q 'from \.\.' src/substrate/producer.py"` returns 0.
- `grep -c '^# NOTE: Seems like an odd way to handle error handling' src/substrate/producer.py` prints `1`.
- `grep -c '^class Producer\[In, Out\]:$' src/substrate/producer.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p; assert p.__file__.endswith('substrate/producer.py') and not hasattr(p, '__path__'); assert substrate.Producer is p.Producer and substrate.on_failure is p.on_failure; assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure'] and p.ProducerShape and p.EmbeddedShape"` returns 0.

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

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; a Producer's derived kind comes from the same `kebab`.

## done criteria

`src/substrate/producer.py` holds Producer, its shapes and `on_failure` under NOTE 14, the folder `producer/` is gone, and every command above returns 0.

## notes

- Inventory instance P5; the plan's layout, "one per part at the package root". `git mv` keeps the history that sprint 051 carried from `producer/definition.py`.
- No path collides: `src/substrate/` holds no `producer.py` before the move, and after step 3 no folder of that name.
- Every importer already reads `substrate.producer` (sprints 029 and 054–114).
- NOTE 14 says a file named `failure.py` misleads. That file went in sprint 115; the NOTE stays with `on_failure` until the pass that settles one error-handling convention for the library removes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file moved, one concept.
