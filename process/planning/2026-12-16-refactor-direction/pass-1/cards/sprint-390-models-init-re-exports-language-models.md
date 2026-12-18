# Sprint 390 — models/__init__.py re-exports language_models

```yaml
---
id: 390
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (the old package's statement). Written against substrate `fbddbee4` as card 388 leaves it.

## scope

Replace the content of `src/substrate/models/__init__.py` — today a licence header, the docstring `"""substrate.agents: the library a model-calling program is built from."""` and NOTE 20 — with a re-export of `substrate.language_models`'s 24 public names under its own `__all__`. NOTE 20 is removed: cards 369–389 carry it out. The property to check: `substrate.models.__all__ == substrate.language_models.__all__`, every name is the same object, and the file holds no `NOTE:` line.

## prerequisites

- 388

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/__init__.py` (10 lines)
- `src/substrate/language_models/__init__.py` (from 388)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/__init__.py`

### Steps

1. Replace the whole content of `src/substrate/models/__init__.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models` at its old path."""

from ..language_models import (
    CLAUDE_FACTOR,
    TOKENIZER_NAME,
    CommandLineResponder,
    CommandMetadata,
    ContextLengthUnknown,
    DeterministicResponder,
    EnsembleResponder,
    IntrospectionUnavailable,
    ModelIntrospection,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    OllamaQuota,
    OllamaResponder,
    ProviderQuota,
    ProviderRateLimited,
    ProviderStatusError,
    RateLimitedResponder,
    Responder,
    SemaphorePool,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
    count_tokens,
)

__all__ = [
    "ModelRequest",
    "ModelResponse",
    "ModelUsage",
    "Responder",
    "CommandMetadata",
    "ModelIntrospection",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
    "DeterministicResponder",
    "EnsembleResponder",
    "RateLimitedResponder",
    "OllamaQuota",
    "ProviderQuota",
    "SemaphorePool",
    "CLAUDE_FACTOR",
    "TOKENIZER_NAME",
    "count_tokens",
    "CommandLineResponder",
    "OllamaResponder",
    "ContextLengthUnknown",
    "IntrospectionUnavailable",
    "ProviderRateLimited",
    "ProviderStatusError",
]
```

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/__init__.py`.

### Content assertions

- `sh -c "! grep -qE 'NOTE:|substrate\.agents' src/substrate/models/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models as o, substrate.language_models as n; assert o.__all__ == n.__all__ and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models tests/agents/test_token_count.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.models` states the same 24 names as `substrate.language_models`, NOTE 20 and the `substrate.agents` docstring are gone, and every command above returns 0.

## notes

- Inventory instances E1 (empty `__init__.py`), D11 (docstring names `substrate.agents`, which does not exist) and N20 (the Architect's comment 20, plan pass 1).
- NOTE 20 asks that the folder be named for language models and organized by provider, "one is a llama, and then one is everything else". `language_models/` holds `ollama/` and, for the rest, `command_line/` and the modules that need no provider (deck Settled M1). The plan: "A NOTE comment is removed by the card that carries it out."
- The old package stays for substrate-ui until pass 5 moves it and pass 6 removes the old path (plan, "Every path substrate-ui imports keeps working").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
