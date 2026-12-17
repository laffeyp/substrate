# Sprint 152 — `ViewName` moves from `names.py` into `view.py`

```yaml
---
id: 152
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as cards 004, 139, 140 and 141 leave `src/substrate/names.py` and cards 046, 047, 127 and 142 leave `src/substrate/view.py`.

## scope

Move the NewType `ViewName` from `src/substrate/names.py` into `src/substrate/view.py`, the module of the part it names: `View.name` and `View.wire_name` are `ViewName`s, and `kind_buffer` builds one. `view.py` stops importing it from `names.py`. The property to check: `substrate.view` defines `ViewName`, `substrate.names` does not, `substrate.ViewName is substrate.view.ViewName`, and every View name derives as before.

## prerequisites

- 141 (`names.py` is the 20-line file quoted below)
- 142 (`view.py` imports `from .names import ViewName as ViewName, kebab`)
- 143–151 (no other file imports `ViewName` from `substrate.names`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/names.py` (20 lines)
- `src/substrate/view.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.view.__all__` stays the seven names `['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']`; `ViewName` is a module name, not added to it.
- NOTE 9 (two comment lines above `@dataclass(frozen=True)` of `class View`) is carried word for word, directly above that decorator.
- `names.py` keeps `InstanceId`, `ContentHash`, `CanonicalValue`, `kebab` and `_wire_kind`, and its `from typing import NewType as _NewType`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/names.py`
- `src/substrate/view.py`

### Steps

1. Run `sh -c "! git grep -nE 'names import (ViewName|.*[ ,]ViewName)' -- src tests research scripts ':!src/substrate/view.py'"`. It returns 0 and prints nothing when no other file imports `ViewName` from `names`. If it prints a line, stop: a prerequisite card has not run.
2. In `src/substrate/names.py`, delete line 8:

```python
ViewName = _NewType("ViewName", str)
```

   Line 9, `InstanceId = _NewType("InstanceId", str)`, becomes line 8. The file is then 19 lines.
3. In `src/substrate/view.py`, change two import lines.

   Old:

```python
from typing import Any, Protocol, runtime_checkable
```

   New:

```python
from typing import Any, NewType, Protocol, runtime_checkable
```

   Old:

```python
from .names import ViewName as ViewName, kebab
```

   New:

```python
from .names import kebab
```

4. In the same file, directly above the line `# NOTE: To me, the view is connected to a bus always, by the Topology. Why then is the bus not a`, put this line, followed by two blank lines:

```python
ViewName = NewType("ViewName", str)
```

   The two blank lines between the last import (the `)` that closes `from .event import (`) and the new line stay; the NOTE and `@dataclass(frozen=True)` follow the new line after two blank lines.
5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/names.py src/substrate/view.py`.

### Content assertions

- `sh -c "! grep -q 'ViewName' src/substrate/names.py"` returns 0.
- `test "$(wc -l < src/substrate/names.py)" -eq 19` returns 0.
- `grep -c '^ViewName = NewType("ViewName", str)$' src/substrate/view.py` prints `1`.
- `grep -c '^from .names import kebab$' src/substrate/view.py` prints `1`.
- `grep -c '^from typing import Any, NewType, Protocol, runtime_checkable$' src/substrate/view.py` prints `1`.
- `grep -c '^# NOTE: To me, the view is connected to a bus always' src/substrate/view.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.names as n, substrate.view as v; assert not hasattr(n, 'ViewName') and substrate.ViewName is v.ViewName and v.ViewName('x') == 'x'; assert v.__all__ == ['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert v.kind_buffer(substrate.RunStarted).name == 'kind-buffer-run-started'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/names.py src/substrate/view.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/names.py src/substrate/view.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/names.py src/substrate/view.py src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/record/test_record_sources_agree.py tests/record/test_record_read_model.py -q`

`mypy` also reads `src/substrate/__init__.py`, which imports `ViewName` from `substrate.view` and changes in no way here: it checks that the defined name is exported. The `--collect-only` command imports every test module, so an importer left on `substrate.names` fails it.

## observation contract

- No record changes by design: every View name is built by the same `kebab` and the same `NewType` call, which returns its argument. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`view.py` defines `ViewName`, `names.py` does not, and every command above returns 0.

## notes

- Gap C of the review; deck Settled 16. After this card `names.py` holds what several parts share: `InstanceId`, `ContentHash`, `CanonicalValue`, `kebab` and `_wire_kind`.
- A module-level name a module defines is exported under mypy strict whether or not `__all__` lists it, so the alias form card 142 used is no longer needed and goes.
- `RunStarted` is a public msgspec Struct; `kind_buffer` names its View `kind-buffer-` and the kebab of the class name, `run-started`.
- Card 153 updates `docs/api.md` and the registry row that name the module `ViewName` is defined in.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
