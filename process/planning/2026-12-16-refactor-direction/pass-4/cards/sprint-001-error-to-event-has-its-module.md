---
id: 001
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 001 — `on_failure` is in `producer/error_to_event.py`

## scope

`producer/error_to_event.py` is created and holds `on_failure`, its code unchanged. In `pyproject.toml` the import contracts name the new module in the place of `producer/failure.py`, which still works and which card 002 reduces to a re-export.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What pass 4 changes in the tree above"
- `src/substrate/producer/failure.py`
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `on_failure` catches `Exception`, never `BaseException`.
- No contract loses a module but `substrate.producer.failure`, whose place the new one takes.

## artifact contract

### Files created

- `src/substrate/producer/error_to_event.py`

### Files modified

- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

Line numbers are those of the files at `9e291616`.

**`src/substrate/producer/error_to_event.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`on_failure`, which wraps a Producer body so that an exception becomes one declared event."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable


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

**`pyproject.toml`**, line 225, the fourth layer of the contract "building blocks: preserve the mapped dependency layers", a part of the line. Old:

```toml
substrate.view.standard | substrate.producer.failure | substrate.installation.home
```

New:

```toml
substrate.view.standard | substrate.producer.error_to_event | substrate.installation.home
```

**`pyproject.toml`**, line 282, in `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers". Old:

```toml
  "substrate.producer.failure",
```

New:

```toml
  "substrate.producer.error_to_event",
```

**`pyproject.toml`**, lines 334 and 341, a part of the `source_modules` line of the contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support". The old text stands once in each line, and both change. Old:

```toml
"substrate.view.standard", "substrate.producer.failure", "substrate.record.replay"
```

New:

```toml
"substrate.view.standard", "substrate.producer.error_to_event", "substrate.record.replay"
```

**`FORM-substrate.md`**, lines 29 and 30, in the tree. Old:

```
    embedded.py
    exceptions.py
    failure.py
```

New:

```
    embedded.py
    error_to_event.py
    exceptions.py
    failure.py
```

### Content assertions

- `grep -q "def on_failure" src/substrate/producer/error_to_event.py`
- `sh -c '! grep -n "substrate.producer.failure" pyproject.toml'`
- `sh -c 'test "$(grep -c "substrate.producer.error_to_event" pyproject.toml)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/error_to_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/error_to_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the code is the function that exists, moved.
- 17: the module is named for what it does, which is to turn an error into an event.
- 19: the one broad catch is the boundary that records the failure, and its line says so.

## done criteria

`substrate.producer.error_to_event.on_failure` exists, and the contracts hold it to the layer that held the old module.

## notes

`CHUNKS.md`, T0, fixes the name. The function stands in two files until card 002, the next card. Two modules of one layer may not import each other, so the old name leaves the contracts here, before the old module imports the new one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the tree, one concept.
