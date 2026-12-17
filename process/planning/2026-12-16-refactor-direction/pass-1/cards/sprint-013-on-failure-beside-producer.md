# Sprint 013 — `on_failure` moves beside Producer

```yaml
---
id: 013
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc` as sprint 007 leaves it.

## scope

Move the function `on_failure`, with the Architect's NOTE comment that sits above it, from `src/substrate/producer/failure.py` into `src/substrate/producer/definition.py`, and leave `failure.py` as a module that re-exports the one name. The property to check: `substrate.producer.failure.on_failure is substrate.producer.definition.on_failure`, and the NOTE's three lines are in `definition.py` word for word.

## prerequisites

- 007 (the import lines and the end of `producer/definition.py` are as that card leaves them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/failure.py` (42 lines)
- `src/substrate/producer/definition.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- NOTE 14 is carried unchanged: three lines, each starting `# `, the first starting `# NOTE: Seems like an odd way to handle error handling.`
- The body of `on_failure` is unchanged, including the `# noqa: BLE001` comment and its reason on the `except` line, as shown in step 2. It still catches `Exception` and not `BaseException`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/producer/failure.py`

### Steps

1. In `src/substrate/producer/definition.py`, add `import functools` above the `collections.abc` import, so the first imports read:

```python
from __future__ import annotations

import functools
from collections.abc import AsyncIterable, AsyncIterator, Callable
```

2. At the end of `src/substrate/producer/definition.py`, after `class EmbeddedShape`, add two blank lines, then lines 23–25 of `src/substrate/producer/failure.py` (the NOTE comment, three lines), then directly under them lines 28–42 of `failure.py` (from `def on_failure(` to `    return wrapped`), all unchanged. The end of `definition.py` then reads:

```python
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

3. Replace the whole of `src/substrate/producer/failure.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `on_failure` at its old path until the last importer has moved."""

from .definition import on_failure

__all__ = ["on_failure"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/producer/definition.py src/substrate/producer/failure.py`. If the formatter puts a blank line between the NOTE and `def on_failure(`, leave it; the NOTE's three lines must stay together and unchanged.

### Content assertions

- `grep -c '^# NOTE: Seems like an odd way to handle error handling' src/substrate/producer/definition.py` prints `1`.
- `grep -c 'Here a file named failure.py is a bit of a mislead' src/substrate/producer/definition.py` prints `1`.
- `grep -c '^def on_failure($' src/substrate/producer/definition.py` prints `1`.
- `sh -c "! grep -qE '^def |NOTE' src/substrate/producer/failure.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer.failure as o, substrate.producer.definition as n; assert o.on_failure is n.on_failure is substrate.on_failure"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/producer/failure.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/producer/failure.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/definition.py src/substrate/producer/failure.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_on_failure.py tests/kernel/test_typed_topology.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`on_failure` and NOTE 14 are in `producer/definition.py`, `failure.py` re-exports the function, and every command above returns 0.

## notes

- Inventory instances N1 and D14. The plan's row for comment 14: "Named for what it does, beside Producer". The function keeps its public name; the module named `failure` stops holding code and is removed once its two outside importers have moved (deck, remaining cards).
- `scripts/strip_comments.py` keeps any comment block that opens `# NOTE:` (its `note_lines`, lines 126–134), so the comment check passes with the NOTE in its new place.
- `functools` is the only import the function adds; `producer/definition.py` stays importable first and alone, as `tests/kernel/test_typed_topology.py` requires of the modules that import it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
