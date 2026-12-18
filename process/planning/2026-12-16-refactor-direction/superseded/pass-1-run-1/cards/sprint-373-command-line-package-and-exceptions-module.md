# Sprint 373 — the language_models.command_line package and its exceptions module

```yaml
---
id: 373
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: the new home is created; card 374 reduces the old class to a re-export). Written against substrate `fbddbee4` as card 369 leaves it.

## scope

Create the package `src/substrate/language_models/command_line/` with `__init__.py`, which states the package's exception, and `exceptions.py`, which defines `HarnessStreamError(RuntimeError)` as `src/substrate/models/command_line/stream_parsers.py:71-72` defines it today. The property to check: `substrate.language_models.command_line.HarnessStreamError` is a subclass of `RuntimeError`, and the package's `__all__` is `["HarnessStreamError"]`.

## prerequisites

- 369 (the parent package `src/substrate/language_models/`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/command_line/stream_parsers.py` (318 lines; the class at lines 71–72)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above, read only

### Invariants

- `process/signals/current.json` is not modified.
- No existing file changes. Until card 374 runs, the class exists twice; nothing imports the new one.

## artifact contract

### Files created

- `src/substrate/language_models/command_line/__init__.py`
- `src/substrate/language_models/command_line/exceptions.py`

### Files modified

- none

### Steps

1. Check that the folder does not exist: `test ! -e src/substrate/language_models/command_line` returns 0.
2. Create `src/substrate/language_models/command_line/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the command-line adapter raises."""


class HarnessStreamError(RuntimeError):
    pass
```

3. Create `src/substrate/language_models/command_line/__init__.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command-line adapter: a model's own program run as a Responder, and its stream parsers."""

from .exceptions import HarnessStreamError

__all__ = ["HarnessStreamError"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/command_line/__init__.py src/substrate/language_models/command_line/exceptions.py`.

### Content assertions

- `grep -c '^class HarnessStreamError(RuntimeError):$' src/substrate/language_models/command_line/exceptions.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.language_models.command_line as c; assert c.__all__ == ['HarnessStreamError'] and c.HarnessStreamError.__bases__ == (RuntimeError,)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/command_line/__init__.py src/substrate/language_models/command_line/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/command_line/__init__.py src/substrate/language_models/command_line/exceptions.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/command_line/__init__.py src/substrate/language_models/command_line/exceptions.py`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.language_models.command_line` exists, states `HarnessStreamError`, and every command above returns 0.

## notes

- Inventory instance X5, first half; deck Settled M2 (one exceptions module per package; `command_line/` is a package of its own, as `topology/` and `runtime/` are in chunk 1).
- The package's docstring already says what the package holds when pass 1 ends; card 389 adds the rest of its statement.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
