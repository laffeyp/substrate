# Sprint 048 — `Predicate` and `completed` move into `predicate/__init__.py`

```yaml
---
id: 048
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprints 017 and 042 leave it.

## scope

Move the code of `src/substrate/predicate/definition.py` (the type alias `Predicate`, the function `completed`, and the Architect's NOTE above the alias) into `src/substrate/predicate/__init__.py`, and leave `predicate/definition.py` as a module that re-exports the two names. The property to check: `substrate.predicate.definition.Predicate is substrate.predicate.Predicate`, the same for `completed`, and `predicate/definition.py` defines nothing.

## prerequisites

- 017, 042 (`predicate/definition.py` is the 35-line file those cards leave)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/definition.py` (35 lines)
- `src/substrate/predicate/__init__.py` (6 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- NOTE 10 is carried unchanged: four comment lines, the first starting `# NOTE: This seems a little odd to me here.`, followed by one blank line and `type Predicate[E] = Callable[[Ctx[E]], bool]`.
- `from ..trigger.context import Ctx` stays a module-level import: `tests/kernel/test_typed_topology.py:93` evaluates `Predicate.__value__` and requires `Ctx`.
- `substrate.predicate.__all__` stays `["Predicate", "completed"]`.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/predicate/definition.py` (created again in step 3, after step 1 moves the old one)

### Files modified

- `src/substrate/predicate/__init__.py`

### Steps

1. `git mv -f src/substrate/predicate/definition.py src/substrate/predicate/__init__.py`. The six-line `__init__.py` is replaced by the 35-line file; its history follows it. Every import in it keeps its dots: the file stays in the same folder.
2. At the end of `src/substrate/predicate/__init__.py`, after the line `    return when`, add two blank lines and:

```python
__all__ = ["Predicate", "completed"]
```

   Line 3, the description `"""The Predicate type alias, a callable from Ctx to bool, and the completed combinator."""`, stays as it is.
3. Create `src/substrate/predicate/definition.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports Predicate and completed at their old path until the last importer has moved."""

from . import Predicate, completed

__all__ = ["Predicate", "completed"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/predicate/__init__.py src/substrate/predicate/definition.py`.

### Content assertions

- `grep -c '^type Predicate\[E\] = Callable\[\[Ctx\[E\]\], bool\]$' src/substrate/predicate/__init__.py` prints `1`.
- `grep -c '^def completed(' src/substrate/predicate/__init__.py` prints `1`.
- `grep -c '^# NOTE: This seems a little odd to me here' src/substrate/predicate/__init__.py` prints `1`.
- `grep -c '^# that is an actual predicate As far as I can tell....$' src/substrate/predicate/__init__.py` prints `1`.
- `sh -c "! grep -qE '^(class|def|type) |NOTE' src/substrate/predicate/definition.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.predicate as p, substrate.predicate.definition as d, substrate.trigger as t; assert d.Predicate is p.Predicate is substrate.Predicate is t.Predicate; assert d.completed is p.completed is substrate.completed; assert p.__all__ == ['Predicate', 'completed']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/__init__.py src/substrate/predicate/definition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/__init__.py src/substrate/predicate/definition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/__init__.py src/substrate/predicate/definition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`predicate/__init__.py` defines `Predicate` and `completed` under NOTE 10 and its one-line description, `predicate/definition.py` re-exports the two names, and every command above returns 0.

## notes

- Inventory instances P1 and D33 (the description `predicate/__init__.py` lacked; the moved file brings the sentence sprint 042 wrote), and NOTE 10.
- `tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports` imports each of four modules first, `substrate.predicate.definition` among them, once under the installed package and once under a `substrate` package whose `__init__.py` has not run, and requires `substrate.trigger.Predicate` to be the object `substrate.predicate.definition` holds. Python runs `predicate/__init__.py` before `predicate/definition.py`; the package imports `substrate.event` and `substrate.trigger.context`, neither of which imports `substrate.predicate` at module level, so every order the test tries still works. The test is in the command list through `tests/kernel`.
- `src/substrate/trigger/__init__.py` resolves `Predicate` from `..predicate.definition` on first use; that path keeps working through the re-export until sprint 109 moves it.
- Four files outside the chunk import `substrate.predicate.definition`; they move in sprints 054–108.
- `substrate.predicate.definition` stays a member of the bottom layer of the import contract; it now imports `substrate.predicate`, which imports only bottom-layer modules.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
