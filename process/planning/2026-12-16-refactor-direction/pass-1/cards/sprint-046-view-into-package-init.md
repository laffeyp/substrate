# Sprint 046 — `View` and `ViewShape` move into `view/__init__.py`

```yaml
---
id: 046
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprints 008, 019, 044 and 045 leave it.

## scope

Move the code of `src/substrate/view/definition.py` (`View`, `ViewShape`, and the Architect's NOTE above `View`) into `src/substrate/view/__init__.py`, and leave `view/definition.py` as a module that re-exports the two names. The property to check: `substrate.view.definition.View is substrate.view.View`, the same for `ViewShape`, and `view/definition.py` defines no class.

## prerequisites

- 008, 019, 044 (`view/definition.py` is the 37-line file those cards leave)
- 045 (`substrate.view.standard` is in the bottom layer of the import contract)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/definition.py` (37 lines)
- `src/substrate/view/__init__.py` (22 lines)
- `src/substrate/view/standard.py`, its import block (it reads `from .definition import View`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above

### Invariants

- `process/signals/current.json` is not modified.
- NOTE 9 is carried unchanged: two comment lines directly above `@dataclass(frozen=True)` of `class View`, the first starting `# NOTE: To me, the view is connected to a bus always`.
- `substrate.view.__all__` stays the same seven names in the same order.
- `view/standard.py` is not changed.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/view/definition.py` (created again in step 4, after step 1 moves the old one)

### Files modified

- `src/substrate/view/__init__.py`

### Steps

1. `git mv -f src/substrate/view/definition.py src/substrate/view/__init__.py`. The 22-line `__init__.py` is replaced by the 37-line file; its history follows it.
2. In `src/substrate/view/__init__.py`, replace line 3.

   Old:

```python
"""View: the declaration of a projection over the Bus, and the shape of the object it makes."""
```

   New:

```python
"""View: a projection over the Bus, the shape of the object it makes, and the standard Views."""
```

3. At the end of `src/substrate/view/__init__.py`, after the line `    def value(self) -> Any: ...` of `ViewShape`, add two blank lines and exactly this:

```python
from .standard import (  # noqa: E402
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)

__all__ = [
    "View",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
]
```

   The import stands below the two classes because `view/standard.py` imports `View` back through `view/definition.py`; `View` must exist before it runs. Sprint 047 removes this import and its `# noqa`.
4. Create `src/substrate/view/definition.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports View and ViewShape at their old path until the last importer has moved."""

from . import View, ViewShape

__all__ = ["View", "ViewShape"]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/view/__init__.py src/substrate/view/definition.py`.

### Content assertions

- `grep -c '^class View\[T\]:$' src/substrate/view/__init__.py` prints `1`.
- `grep -c '^class ViewShape(Protocol):$' src/substrate/view/__init__.py` prints `1`.
- `grep -c '^# NOTE: To me, the view is connected to a bus always' src/substrate/view/__init__.py` prints `1`.
- `grep -c '^# parameter of the view class? Elsewhere, is the view a parameter of the Bus?$' src/substrate/view/__init__.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) |NOTE' src/substrate/view/definition.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.view.definition as d, substrate.view.standard as s; assert d.View is v.View is substrate.View and d.ViewShape is v.ViewShape; assert v.__all__ == ['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert all(getattr(v, n) is getattr(s, n) for n in v.__all__[1:]); assert isinstance(v.KindCount('X'), v.ViewShape)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.view.definition as d; import substrate.view as v; assert d.View is v.View and d.__file__.endswith('view/definition.py')"` returns 0. (`view/definition.py` imported first, under a bare `substrate` package.)
- `uv run --locked --extra dev --python 3.12 python -c "import ast; d = ast.get_docstring(ast.parse(open('src/substrate/view/__init__.py').read())); assert d and '\n' not in d"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`view/__init__.py` defines `View` and `ViewShape` under NOTE 9 and a one-line description, `view/definition.py` re-exports the two names, and every command above returns 0.

## notes

- Inventory instances P2 and D33 (the description `view/__init__.py` lacked), and NOTE 9, which goes with the class it concerns.
- `# noqa: E402` is an instruction to ruff; `scripts/strip_comments.py` keeps it (its `DIRECTIVE` pattern, line 27). ruff 0.15.17 reads the `noqa` on the first line of a parenthesised import.
- 18 files outside the chunk and several inside it import `substrate.view.definition`; they keep working through the re-export and move in sprints 054–114.
- `substrate.view.definition` now imports `substrate.view`, which imports `substrate.view.standard`. Sprint 045 put that module in the bottom layer, so no contract breaks.
- `ViewShape` is not added to `__all__`: the list is the package's public names, and plan pass 3 removes the shape. A name a module defines itself is importable without being listed.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
