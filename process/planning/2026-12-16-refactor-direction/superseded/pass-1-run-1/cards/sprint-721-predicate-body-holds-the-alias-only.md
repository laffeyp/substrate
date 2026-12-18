# Sprint 721 — `predicate/_predicate.py` holds the Predicate type only

```yaml
---
id: 721
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the move in card 720). Written against substrate `61e620a5` as cards 719 and 720 leave it.

## scope

Remove from `src/substrate/predicate/_predicate.py` the copy of `completed` that card 720 moved, drop the imports only it used (`Any`, `TYPE_CHECKING`, `PRODUCER_COMPLETED`, `Producer`), and replace the module docstring with one sentence that says what the file now holds. The property to check: `_predicate.py` defines `Predicate` and nothing else public, and `substrate.predicate` serves the same two names.

## prerequisites

- 719 (`predicate/_predicate.py` reads as that card leaves it)
- 720 (`predicate/__init__.py` imports only `Predicate` from `._predicate`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/_predicate.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/predicate/_predicate.py`

### Invariants

- `process/signals/current.json` is not modified.
- The NOTE comment and `type Predicate[E] = Callable[[Ctx[E]], bool]` are not changed.
- Only `_predicate.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/_predicate.py`

### Steps

1. Delete `completed`.

   Old:

```python
type Predicate[E] = Callable[[Ctx[E]], bool]


def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
```

   New:

```python
type Predicate[E] = Callable[[Ctx[E]], bool]
```

2. Replace the docstring and the imports.

   Old:

```python
"""The Predicate type alias, a callable from Ctx to bool, and the completed combinator."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from ..event import PRODUCER_COMPLETED
from ..trigger import Ctx

if TYPE_CHECKING:
    from ..producer import Producer


# NOTE:
```

   New:

```python
"""Predicate: the type of a rule a Trigger checks, a callable from Ctx to bool."""

from __future__ import annotations

from collections.abc import Callable

from ..trigger import Ctx


# NOTE:
```

   (The old block's last line is the start of line 17, `# NOTE: This seems a little odd to me here. ...`; only the lines above it change.)

### Content assertions

- `sh -c "! grep -qE 'completed|PRODUCER_COMPLETED|TYPE_CHECKING|Producer' src/substrate/predicate/_predicate.py"` returns 0.
- `tail -n 1 src/substrate/predicate/_predicate.py` prints `type Predicate[E] = Callable[[Ctx[E]], bool]`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.predicate as p, substrate.predicate._predicate as b; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'Callable', 'Ctx')} == {'Predicate'}; assert p.Predicate is b.Predicate and callable(p.completed)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed.
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The Predicate part is `__init__.py`, `_predicate.py` and `_completed.py`, one concern each, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Predicate. The NOTE comment above the alias says the module does not model a predicate; pass 3 makes the Predicate a rule object (plan, pass 3). This card only moves code.
- The NOTE's text contains "predicate" in lower case and "Predicate"; the first content assertion's pattern matches neither (`completed`, `PRODUCER_COMPLETED`, `TYPE_CHECKING`, `Producer` with a capital P). The NOTE reads "Complete it?" with a capital C, which `completed` does not match.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
