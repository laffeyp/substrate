# Sprint 384 — move the Ollama introspection into language_models

```yaml
---
id: 384
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 372 and 383 leave it.

## scope

Move `src/substrate/models/ollama/introspection.py` to `src/substrate/language_models/ollama/introspection.py`, give it a one-sentence description, and take `ContextLengthUnknown` from `..exceptions`; the moved module's `from .connection import show_model` now reaches the connection at the new place (card 383). The old path becomes a module that re-exports `context_tokens` and `vision_capable`. The property to check: both functions are the same objects at both paths.

## prerequisites

- 372, 383

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/introspection.py` (30 lines, as card 372 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No function body changes.
- `src/substrate/models/ollama/responder.py`, which does `from . import introspection` and calls `introspection.context_tokens` and `introspection.vision_capable`, keeps working through the re-export.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/ollama/introspection.py`

### Files modified

- `src/substrate/models/ollama/introspection.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/ollama/introspection.py src/substrate/language_models/ollama/introspection.py`.
2. In `src/substrate/language_models/ollama/introspection.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line.

```python
"""What an Ollama model reports about itself: its context length and whether it reads images."""

```

3. In the same file, replace the exceptions import (line 7 after step 2).

   Old:

```python
from ...language_models.exceptions import ContextLengthUnknown
```

   New:

```python
from ..exceptions import ContextLengthUnknown
```

   The line after it, `from .connection import show_model`, stays.
4. Create `src/substrate/models/ollama/introspection.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.ollama.introspection` at its old path."""

from ...language_models.ollama.introspection import context_tokens, vision_capable

__all__ = ["context_tokens", "vision_capable"]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/ollama/introspection.py src/substrate/models/ollama/introspection.py`.

### Content assertions

- `grep -c '^from \.\.exceptions import ContextLengthUnknown$' src/substrate/language_models/ollama/introspection.py` prints `1`.
- `grep -c '^from \.connection import show_model$' src/substrate/language_models/ollama/introspection.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.ollama.introspection as o, substrate.language_models.ollama.introspection as n; assert o.context_tokens is n.context_tokens and o.vision_capable is n.vision_capable; assert n.show_model.__module__ == 'substrate.language_models.ollama.connection'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/ollama/introspection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/ollama/introspection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/ollama/introspection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`introspection.py` lives in `language_models/ollama/` with a one-sentence description, the old path re-exports its two functions, and every command above returns 0.

## notes

- Inventory instances D8 and M1, for this module.
- No file outside `models/` imports this module; substrate-ui does not. After 385 nothing imports the old path, and it is removed (deck rows).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
