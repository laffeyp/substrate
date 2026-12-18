# Sprint 139 — `TriggerId` and `always` move from `names.py` into `trigger.py`

```yaml
---
id: 139
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `0aaa53d0`, whose `src/` is that of `2f3fb7fc`, as card 004 leaves `src/substrate/names.py` and cards 052, 053, 109 and 128 leave `src/substrate/trigger.py`.

## scope

Move the NewType `TriggerId` and the always-true predicate `always` from `src/substrate/names.py` into `src/substrate/trigger.py`, the module of the part that uses them: `Trigger.id` returns a `TriggerId`, and `always` is the default of `Trigger.when`. `names.py` keeps only what several parts share. The property to check: `substrate.trigger` defines both names, `substrate.names` defines neither, and a Trigger built without `when` still takes `always` and derives the same id.

## prerequisites

- 004 (`names.py` is the 27-line file quoted below)
- 128 (`trigger.py` exists, with the import lines quoted below)
- 138 (`topology/definition.py` no longer imports `always` from `substrate.names`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/names.py` (27 lines)
- `src/substrate/trigger.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `always` keeps its name, its one parameter `_c` and its body, so `Trigger.id`'s test `when_name in ("always", "<lambda>")` gives the same ids.
- `substrate.trigger.__all__` keeps its eleven names; `TriggerId` and `always` are module names, not added to it.
- `trigger.py` still does not import `substrate.predicate` at module level (deck, Settled 11).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/names.py`
- `src/substrate/trigger.py`

### Steps

1. In `src/substrate/names.py`, delete line 9:

```python
TriggerId = _NewType("TriggerId", str)
```

2. In the same file, delete the last four lines (lines 24–27 before step 1; the two blank lines after `_wire_kind` and the function):

```python


def always(_c):  # type: ignore[no-untyped-def]
    return True
```

   The file then ends with `    return wk if isinstance(wk, str) else t.__name__` and is 22 lines.
3. In `src/substrate/trigger.py`, change two import lines.

   Old:

```python
from typing import TYPE_CHECKING, Any, overload
```

   New:

```python
from typing import TYPE_CHECKING, Any, NewType, overload
```

   Old:

```python
from .names import TriggerId, always, kebab
```

   New:

```python
from .names import kebab
```

4. In the same file, directly above the line `class Logical(Struct, frozen=True):`, put these lines, followed by two blank lines:

```python
TriggerId = NewType("TriggerId", str)


def always(_c):  # type: ignore[no-untyped-def]
    return True
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/names.py src/substrate/trigger.py`.

### Content assertions

- `sh -c "! grep -qE 'TriggerId|def always' src/substrate/names.py"` returns 0.
- `test "$(wc -l < src/substrate/names.py)" -eq 22` returns 0.
- `grep -c '^TriggerId = NewType("TriggerId", str)$' src/substrate/trigger.py` prints `1`.
- `grep -c '^def always(_c):  # type: ignore\[no-untyped-def\]$' src/substrate/trigger.py` prints `1`.
- `grep -c '^from .names import kebab$' src/substrate/trigger.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.names as n, substrate.trigger as t; assert not hasattr(n, 'TriggerId') and not hasattr(n, 'always'); assert t.always(None) is True and t.Trigger.__dataclass_fields__['when'].default is t.always; assert len(t.__all__) == 11"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; q = types.ModuleType('substrate'); q.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = q; import substrate.trigger as t; assert 'substrate.predicate' not in sys.modules and t.TriggerId('x') == 'x'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/names.py src/substrate/trigger.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/names.py src/substrate/trigger.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/names.py src/substrate/trigger.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_to_registration.py tests/kernel/test_runtime.py tests/library/test_joins.py tests/test_public_api.py -q`

## observation contract

- No record changes by design: every Trigger id is derived by the same code from the same names, and the run records carry the ids. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`trigger.py` defines `TriggerId` and `always`, `names.py` defines neither, and every command above returns 0.

## notes

- Gap C of the review. Who uses the two names at `0aaa53d0`: `TriggerId` and `always` only `src/substrate/trigger/definition.py:19` (and `always` the private alias card 138 removes). After cards 020, 053 and 128 that use is `trigger.py`'s, and `git grep -nwE 'TriggerId|always' -- '*.py'` finds no other importer in `src`, `tests`, `research` or `scripts`. `docs/api.md:87` writes `when=always` as the signature shows it; the text does not name a module.
- `always` keeps its untyped signature and its `# type: ignore[no-untyped-def]`, as in `names.py`; pass 3 replaces the callable predicate with a rule object (plan, pass 3), and this card changes where it lives, not what it is.
- After this card `names.py` holds `ProducerKind`, `RouteId`, `ViewName`, `InstanceId`, `ContentHash`, `CanonicalValue`, `kebab` and `_wire_kind`; cards 140 and 141 take the next two, and the `ViewName` chain the third ("Review corrections").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
