# Sprint 376 — move model_capabilities into language_models

```yaml
---
id: 376
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 369, 370 and 375 leave it.

## scope

Move `src/substrate/models/model_capabilities.py` to `src/substrate/language_models/model_capabilities.py`, give it a one-sentence description, and take its two exceptions from the sibling `.exceptions`; the old path becomes a module that re-exports the seven names its importers use. The property to check: each of the seven names is the same object at both paths.

## prerequisites

- 370, 375 (the new module's `from .model_call import ModelUsage` needs `language_models/model_call.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/model_capabilities.py` (54 lines, as card 370 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No Protocol body changes.
- Every importer of `substrate.models.model_capabilities`, in substrate and in substrate-ui, keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/model_capabilities.py`

### Files modified

- `src/substrate/models/model_capabilities.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/model_capabilities.py src/substrate/language_models/model_capabilities.py`.
2. In `src/substrate/language_models/model_capabilities.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line.

```python
"""Protocols a Responder may also meet: tool calls, streaming, command metadata, introspection."""

```

3. In the same file, replace the two exception imports (lines 10–11 after step 2).

   Old:

```python
from ..language_models.exceptions import ContextLengthUnknown as ContextLengthUnknown
from ..language_models.exceptions import IntrospectionUnavailable as IntrospectionUnavailable
```

   New:

```python
from .exceptions import ContextLengthUnknown as ContextLengthUnknown
from .exceptions import IntrospectionUnavailable as IntrospectionUnavailable
```

4. Create `src/substrate/models/model_capabilities.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.model_capabilities` at its old path."""

from ..language_models.model_capabilities import (
    CommandMetadata,
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)

__all__ = [
    "CommandMetadata",
    "ContextLengthUnknown",
    "IntrospectionUnavailable",
    "ModelIntrospection",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/model_capabilities.py src/substrate/models/model_capabilities.py`.

### Content assertions

- `grep -c '^class ' src/substrate/language_models/model_capabilities.py` prints `5`.
- `grep -c '^from \.exceptions import' src/substrate/language_models/model_capabilities.py` prints `2`.
- `sh -c "! grep -q '^class ' src/substrate/models/model_capabilities.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.model_capabilities as o, substrate.language_models.model_capabilities as n; assert all(getattr(o, k) is getattr(n, k) for k in o.__all__) and len(o.__all__) == 7"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/model_capabilities.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/model_capabilities.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/model_capabilities.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`model_capabilities.py` lives in `language_models/` with a one-sentence description, the old path re-exports its seven names, and every command above returns 0.

## notes

- Inventory instances D6 and M1, for this module.
- The seven names are every name an importer takes from the old path in substrate and substrate-ui (inventory I-5).
- After this card, `models/ollama/introspection.py` and `models/ollama/connection.py` no longer import this module (card 372).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
