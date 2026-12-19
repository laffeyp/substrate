---
id: 002
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 002 — `producer/failure.py` is the old path

## scope

`producer/failure.py` becomes the re-export of `on_failure` from `producer/error_to_event.py`, deprecated until pass 6, and comment 14 goes. The package's face imports the function from the new module.

## prerequisites

- 001 (creates `producer/error_to_event.py` and takes the old name out of the contracts)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4
- `src/substrate/producer/failure.py`
- `src/substrate/producer/definition.py`, an old path in the same form
- `src/substrate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.on_failure`, `substrate.producer.failure.on_failure` and `substrate.producer.error_to_event.on_failure` are one function.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/failure.py`
- `src/substrate/__init__.py`

### Edits

Line numbers are those of the files at `9e291616`.

**`src/substrate/producer/failure.py`**, lines 3–29, the rest of the file. Old:

```python
"""`on_failure`, which wraps a Producer body so that an exception becomes one declared event."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable

# NOTE: Seems like an odd way to handle error handling. Couldn't all error handling files in this
# entire repo kind of look the same and be named the same thing? I'm sure there are just common
# Python conventions for that.... Here a file named failure.py is a bit of a mislead...


def on_failure[In, Out](
    body: Callable[[In], AsyncIterator[Out]],
    *,
    emit: Callable[[In, Exception], Out],
) -> Callable[[In], AsyncIterator[Out]]:

    @functools.wraps(body)
    async def wrapped(inp: In) -> AsyncIterator[Out]:
        try:
            async for event in body(inp):
                yield event
        except Exception as exc:  # noqa: BLE001 — the one declared swallow: `emit` records the failure
            yield emit(inp, exc)

    return wrapped
```

New:

```python
"""The old path of `error_to_event.py`, deprecated and kept for the modules that import it."""

from .error_to_event import on_failure

__all__ = ["on_failure"]
```

**`src/substrate/__init__.py`**, line 12. Old:

```python
from .producer.failure import on_failure
```

New:

```python
from .producer.error_to_event import on_failure
```

### Content assertions

- `sh -c '! grep -n "NOTE" src/substrate/producer/failure.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; from substrate.producer import error_to_event, failure; assert substrate.on_failure is failure.on_failure is error_to_event.on_failure"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/failure.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/failure.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_on_failure.py tests/test_public_api.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the docstring says what the module is, in one sentence.
- 12: one function, in one place.

## done criteria

The function is defined once, and the old path gives the same object.

## notes

This is comment 14, which the plan gives to pass 4. `lint-imports` runs because the old module now imports a module the contracts name.

`docs/api.md` names `on_failure` and no module path, so it does not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
