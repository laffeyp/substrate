# Sprint 375 — move model_call into language_models

```yaml
---
id: 375
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 369 and 370 leave it.

## scope

Move `src/substrate/models/model_call.py` to `src/substrate/language_models/model_call.py`, give it a one-sentence description, and take `ProviderStatusError` from the sibling `.exceptions`; the old path becomes a module that re-exports the seven names its importers use. The property to check: `substrate.models.model_call.ModelRequest is substrate.language_models.model_call.ModelRequest`, and likewise for the other six names.

## prerequisites

- 369, 370

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/model_call.py` (51 lines, as card 370 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No class or function body changes.
- Every importer of `substrate.models.model_call`, in substrate and in substrate-ui, keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/model_call.py`

### Files modified

- `src/substrate/models/model_call.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/model_call.py src/substrate/language_models/model_call.py`.
2. In `src/substrate/language_models/model_call.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line.

```python
"""A model call's request, response and usage, and the Responder protocol that answers one."""

```

3. In the same file, replace the import of `ProviderStatusError` (line 11 after step 2).

   Old:

```python
from ..language_models.exceptions import ProviderStatusError as ProviderStatusError
```

   New:

```python
from .exceptions import ProviderStatusError as ProviderStatusError
```

4. Create `src/substrate/models/model_call.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.model_call` at its old path."""

from ..language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    ProviderStatusError,
    Responder,
    joined_prompt,
    parse_retry_after,
)

__all__ = [
    "ModelRequest",
    "ModelResponse",
    "ModelUsage",
    "ProviderStatusError",
    "Responder",
    "joined_prompt",
    "parse_retry_after",
]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/model_call.py src/substrate/models/model_call.py`.

### Content assertions

- `grep -c '^class ' src/substrate/language_models/model_call.py` prints `4` (`ModelUsage`, `ModelRequest`, `ModelResponse`, `Responder`).
- `grep -c '^from \.exceptions import ProviderStatusError as ProviderStatusError$' src/substrate/language_models/model_call.py` prints `1`.
- `sh -c "! grep -q '^class ' src/substrate/models/model_call.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.model_call as o, substrate.language_models.model_call as n; assert all(getattr(o, k) is getattr(n, k) for k in o.__all__) and len(o.__all__) == 7"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/model_call.py src/substrate/models/model_call.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/model_call.py src/substrate/models/model_call.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/model_call.py src/substrate/models/model_call.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models tests/agents/test_token_count.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`model_call.py` lives in `language_models/` with a one-sentence description, the old path re-exports its seven names, and every command above returns 0.

## notes

- Inventory instances D5 (no description) and M1 (the package's name), for this module.
- The seven names are every name an importer takes from `substrate.models.model_call` in substrate and in substrate-ui (`ca6087b5`), by the search recorded in the deck's inventory (I-5).
- The modules still in `models/` import `.model_call` and now reach the re-export; each moves in a later card.
- The re-export follows chunk 1's form for an old place (deck chunk 1, Settled 6; card 003).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
