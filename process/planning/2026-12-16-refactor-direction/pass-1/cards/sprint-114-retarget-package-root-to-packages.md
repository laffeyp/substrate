# Sprint 114 — `substrate/__init__.py` imports the parts by package path

```yaml
---
id: 114
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 029, 034, 046–049 and 051–053 leave it.

## scope

Change the six imports in `src/substrate/__init__.py` that name `substrate.producer.embedded` or a `definition`, `standard` or `context` module of the four part packages, so each names `substrate.embedded` or the package. `__all__` is not touched. The property to check: the file names none of those modules, and `substrate.__all__` is the same 117 names, each still an attribute.

## prerequisites

- 029 (the import statements are as that card leaves them)
- 046, 047 (`View` and the standard Views in `substrate.view`), 048 (`Predicate`, `completed` in `substrate.predicate`), 049 (`substrate.embedded`), 051 (`Producer` in `substrate.producer`), 052 (`Ctx` in `substrate.trigger`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- `__all__` and the `__version__` block do not change.
- The order of the import statements does not change; the embedded-run import stays the first.
- The imports of `.topology.definition`, `.topology.join`, `.topology.builder`, `.topology.registration`, `.topology.exceptions`, `.termination.policy` and `.termination.recipes` stay: those packages keep their modules (deck, Settled 2).

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`

### Steps

1. Change the first line of the first import; its three names and its `)` stay.

   Old:

```python
from .producer.embedded import (
```

   New:

```python
from .embedded import (
```

2. Change the import of `Ctx`.

   Old:

```python
from .trigger.context import Ctx
```

   New:

```python
from .trigger import Ctx
```

3. Change the import of `Producer`.

   Old:

```python
from .producer.definition import Producer
```

   New:

```python
from .producer import Producer
```

4. Change two consecutive lines.

   Old:

```python
from .view.definition import View
from .predicate.definition import Predicate, completed
```

   New:

```python
from .view import View
from .predicate import Predicate, completed
```

5. Change the first line of the last import before `from importlib.metadata import PackageNotFoundError`; its six names and its `)` stay.

   Old:

```python
from .view.standard import (
```

   New:

```python
from .view import (
```

### Content assertions

- `sh -c "! grep -qE '(producer|trigger|view|predicate)\.(definition|context|standard|embedded|failure)' src/substrate/__init__.py"` returns 0.
- `grep -c '^from .embedded import ($' src/substrate/__init__.py` prints `1`.
- `grep -c '^from .view import' src/substrate/__init__.py` prints `2`.
- `grep -c '^from .producer import' src/substrate/__init__.py` prints `2`.
- `grep -c '^from .trigger import' src/substrate/__init__.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.embedded as e, substrate.view as v, substrate.trigger as t, substrate.predicate as p, substrate.producer as q; assert len(substrate.__all__) == 117 and len(set(substrate.__all__)) == 117; assert all(hasattr(substrate, n) for n in substrate.__all__); assert substrate.Embedded is e.Embedded and substrate.View is v.View and substrate.KindCount is v.KindCount and substrate.Ctx is t.Ctx and substrate.Predicate is p.Predicate and substrate.Producer is q.Producer"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_error_hierarchy.py tests/kernel/test_typed_topology.py tests/library/test_composition.py tests/command_line/test_main_module.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`substrate/__init__.py` imports the embedded-run names from `substrate.embedded` and the four parts from their packages, exports the same 117 names, and every command above returns 0.

## notes

- This is the importer every substrate-ui file reaches first. No name in `__all__` moves, so no substrate-ui file changes (deck, Settled 12).
- The file then has two imports from `.view` (`View`, and the six standard names), two from `.producer` (`on_failure`, `Producer`) and two from `.trigger` (`Ctx`, and the policies). They are left as separate statements so that each change is one line and the import order is unchanged.
- The import-order test in `tests/kernel/test_typed_topology.py` checks, under the installed package, that each trigger name `substrate` exports is the object `substrate.trigger` holds; it is in the command list.
- After this card the root package no longer imports `substrate.producer.embedded`; sprint 116 removes that file once the four importers outside the chunk have moved.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
