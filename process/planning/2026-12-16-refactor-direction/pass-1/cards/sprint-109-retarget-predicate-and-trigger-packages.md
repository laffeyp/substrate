# Sprint 109 — the predicate and trigger packages import each other, Producer and View by package path

```yaml
---
id: 109
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 046–048 and 051–053 leave it.

## scope

Change the imports in `src/substrate/predicate/__init__.py` (two lines) and `src/substrate/trigger/__init__.py` (four lines) that name `.definition` or `.context` modules of the part packages, so each names the package that now holds the thing: `substrate.trigger`, `substrate.producer`, `substrate.predicate`, `substrate.view`. The property to check: neither file names a `definition` or `context` module, and the import-order test still passes eight times.

## prerequisites

- 046 (`View`, `ViewShape` in `substrate.view`), 048 (`Predicate` in `substrate.predicate`), 051 (`Producer` in `substrate.producer`)
- 052, 053 (`Ctx` and the Trigger in `substrate.trigger`; the lines quoted below are as 053 leaves them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/__init__.py`
- `src/substrate/trigger/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the six import lines below change. NOTE 10 in `predicate/__init__.py` stays word for word where it is.
- `predicate/__init__.py` imports `Ctx` at module level; `trigger/__init__.py` imports `Predicate` only under `TYPE_CHECKING` and inside `__getattr__` (deck, Settled 11).

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/__init__.py`
- `src/substrate/trigger/__init__.py`

### Steps

1. In `src/substrate/predicate/__init__.py`, change two lines.

   Old:

```python
from ..trigger.context import Ctx

if TYPE_CHECKING:
    from ..producer.definition import Producer
```

   New:

```python
from ..trigger import Ctx

if TYPE_CHECKING:
    from ..producer import Producer
```

2. In `src/substrate/trigger/__init__.py`, change the last module-level import.

   Old:

```python
from ..producer.definition import Producer
```

   New:

```python
from ..producer import Producer
```

3. In the same file, change two lines of the `TYPE_CHECKING` block (the `Slot` line between them stays).

   Old:

```python
    from ..predicate.definition import Predicate as Predicate
    from ..route import Slot
    from ..view.definition import View, ViewShape
```

   New:

```python
    from ..predicate import Predicate as Predicate
    from ..route import Slot
    from ..view import View, ViewShape
```

4. In `__getattr__` of the same file, change the import.

   Old:

```python
    from ..predicate.definition import Predicate

    value: Any = Predicate
```

   New:

```python
    from ..predicate import Predicate

    value: Any = Predicate
```

### Content assertions

- `sh -c "! grep -qE '\.(definition|context|standard) import' src/substrate/predicate/__init__.py src/substrate/trigger/__init__.py"` returns 0.
- `grep -c '^from ..trigger import Ctx$' src/substrate/predicate/__init__.py` prints `1`.
- `grep -c 'from ..predicate import Predicate' src/substrate/trigger/__init__.py` prints `2`.
- `grep -c '^from ..producer import Producer$' src/substrate/trigger/__init__.py` prints `1`.
- `grep -c '^# NOTE:' src/substrate/predicate/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.trigger as t; assert 'substrate.predicate' not in sys.modules; import substrate.predicate as q; assert t.Predicate is q.Predicate and not [m for m in sys.modules if m.endswith(('.definition', '.context'))]"` returns 0. (Under a bare `substrate` package the two packages load each other and no inner module.)

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/__init__.py src/substrate/trigger/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/__init__.py src/substrate/trigger/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/__init__.py src/substrate/trigger/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q -k test_trigger_import_orders_and_exports` reports `8 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither package file names a `definition` or `context` module, the import-order test passes eight times, and every command above returns 0.

## notes

- "Importers inside the chunk" of the inventory, for the paths sprints 046–053 turned into re-exports.
- The import-order test still imports `substrate.predicate.definition`, `substrate.trigger.context` and `substrate.trigger.definition`; those files exist as re-exports until sprints 122 and 123, and the test's identities hold through them. `Predicate.__value__` is evaluated in `predicate/__init__.py`, where `Ctx` is now the name imported from `substrate.trigger`: the same class.
- `substrate.predicate`, `substrate.trigger`, `substrate.producer` and `substrate.view` are package files outside the layers of the import contract until sprint 117 names them; each imports only bottom-layer modules, so every chain through them stays inside the bottom layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
