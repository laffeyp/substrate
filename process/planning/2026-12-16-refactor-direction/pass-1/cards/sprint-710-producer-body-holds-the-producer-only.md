# Sprint 710 — `producer/_producer.py` holds the Producer only

```yaml
---
id: 710
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the moves in cards 708 and 709). Written against substrate `61e620a5` as cards 707–709 leave it.

## scope

Remove from `src/substrate/producer/_producer.py` the copies of `ProducerShape`, `ProducerFactory`, `EmbeddedShape` and `on_failure` that cards 708 and 709 moved, drop the imports only they used (`functools`, `AsyncIterable`, `runtime_checkable`, `Event`), and replace the module docstring with one sentence that says what the file now holds. The property to check: `_producer.py` defines `ProducerKind`, `Body`, `ContextBody` and `Producer` and nothing else public, and `substrate.producer` serves the same names.

## prerequisites

- 707 (`producer/_producer.py` reads as that card leaves it)
- 708, 709 (`producer/__init__.py` imports nothing from `._producer` but `Body`, `ContextBody`, `Producer`, `ProducerKind`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/_producer.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/_producer.py`

### Invariants

- `process/signals/current.json` is not modified.
- `ProducerKind`, `Body`, `ContextBody` and `Producer` are not changed.
- Only `_producer.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/_producer.py`

### Steps

1. Delete everything after `Producer.kind`.

   Old:

```python
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")


@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...


# NOTE: Seems like an odd way to handle error handling. Couldn't all error handling files in this
# entire repo kind of look the same and be named the same thing? I'm sure there are just common
# Python conventions for that.... Here a file named failure.py is a bit of a mislead...
def on_failure(
    body: Callable[[Any], AsyncIterator[Any]],
    *,
    emit: Callable[[Any, Exception], Any],
) -> Callable[[Any], AsyncIterator[Any]]:

    @functools.wraps(body)
    async def wrapped(inp: Any) -> AsyncIterator[Any]:
        try:
            async for event in body(inp):
                yield event
        except Exception as exc:  # noqa: BLE001 — the one declared swallow: `emit` records the failure
            yield emit(inp, exc)

    return wrapped
```

   New:

```python
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")
```

2. Replace the docstring and the imports.

   Old:

```python
"""Producer and the body it is declared from, the shapes the runtime drives, and on_failure."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterable, AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING, runtime_checkable

from ..names import kebab
from ..event import Event

if TYPE_CHECKING:
```

   New:

```python
"""Producer: the declaration of a Producer, the body it runs, and the kind it is named by."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING

from ..names import kebab

if TYPE_CHECKING:
```

### Content assertions

- `sh -c "! grep -qE 'ProducerShape|EmbeddedShape|ProducerFactory|on_failure|functools|runtime_checkable|AsyncIterable|Event' src/substrate/producer/_producer.py"` returns 0.
- `tail -n 1 src/substrate/producer/_producer.py` prints `        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.producer as p, substrate.producer._producer as b; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'AsyncIterator', 'Callable', 'dataclass', 'StrEnum', 'Any', 'NewType', 'Protocol', 'TYPE_CHECKING', 'kebab')} == {'ProducerKind', 'Body', 'ContextBody', 'Producer'}; assert all(hasattr(p, n) for n in p.__all__ + ['ProducerKind', 'ProducerShape', 'ProducerFactory', 'EmbeddedShape'])"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The Producer part is `__init__.py`, `_producer.py`, `_shapes.py` and `_on_failure.py`, one concern each, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Producer.
- The docstring is held by the rule `max-doc-length = 100` (W505); the new line is 93 characters.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
