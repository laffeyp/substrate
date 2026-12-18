# Sprint 709 — `on_failure` moves to `producer/_on_failure.py`

```yaml
---
id: 709
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as cards 707 and 708 leave it.

## scope

Create `src/substrate/producer/_on_failure.py` holding `on_failure` with its NOTE comment, copied from `src/substrate/producer/_producer.py`, and change `src/substrate/producer/__init__.py` to import `on_failure` from `._on_failure`. Card 710 removes the copy left in `_producer.py`. The property to check: `substrate.producer.on_failure` and `substrate.on_failure` are the function defined in `substrate.producer._on_failure`, and `__all__` is unchanged.

## prerequisites

- 707 (`producer/_producer.py` exists)
- 708 (`producer/__init__.py` reads as that card leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/__init__.py`
- `src/substrate/producer/_producer.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/__init__.py`
- `src/substrate/producer/_producer.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/producer/_producer.py` is not modified by this card.
- The function, its NOTE comment and its `noqa: BLE001` line are carried character for character.

## artifact contract

### Files created

- `src/substrate/producer/_on_failure.py`

### Files modified

- `src/substrate/producer/__init__.py`

### Steps

1. Create `src/substrate/producer/_on_failure.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""on_failure: wraps a Producer body so its exception becomes one declared event."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable
from typing import Any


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

2. In `src/substrate/producer/__init__.py`:

   Old:

```python
from ._producer import (
    Body,
    ContextBody,
    Producer,
    ProducerKind as ProducerKind,
    on_failure,
)
```

   New:

```python
from ._on_failure import on_failure
from ._producer import Body, ContextBody, Producer, ProducerKind as ProducerKind
```

### Content assertions

- `test -f src/substrate/producer/_on_failure.py` returns 0.
- `grep -c 'noqa: BLE001' src/substrate/producer/_on_failure.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p, substrate.producer._on_failure as f; assert p.on_failure is f.on_failure is substrate.on_failure; assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/__init__.py src/substrate/producer/_on_failure.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/__init__.py src/substrate/producer/_on_failure.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/__init__.py src/substrate/producer/_on_failure.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_on_failure.py -q` returns 0 (it is inside `tests/kernel` above; named here because it is the test of the moved function).
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`on_failure` lives in `producer/_on_failure.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Producer, concern "failure wrapper"; Settled 3. The plan's names table gives `on_failure` "Named for what it does, beside Producer": the module is named for the function, inside the Producer part.
- The pre-commit BLE001-rationale gate reads the `noqa` line; it moves unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
