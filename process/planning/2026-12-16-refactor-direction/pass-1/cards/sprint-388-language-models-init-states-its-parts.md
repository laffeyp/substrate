# Sprint 388 — language_models/__init__.py states its parts

```yaml
---
id: 388
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package statement). Written against substrate `fbddbee4` as cards 369–387 leave it.

## scope

Replace the content of `src/substrate/language_models/__init__.py`, which since card 369 states only the four exceptions, with a statement of the package's public parts: the request and response types and the Responder protocol, the capability protocols, the three Responders that need no provider package (deterministic, ensemble, rate-limited) with the quota types, the token count, the two provider Responders, and the four exceptions. The property to check: every name in `substrate.language_models.__all__` resolves, and each is the object its module defines.

## prerequisites

- 369, 375, 376, 377, 378, 379, 381, 385, 387

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/language_models/__init__.py` (17 lines, from 369)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- The docstring line stays as card 369 wrote it.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/language_models/__init__.py`

### Steps

1. Replace the whole content of `src/substrate/language_models/__init__.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

from .exceptions import (
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ProviderRateLimited,
    ProviderStatusError,
)
from .model_call import ModelRequest, ModelResponse, ModelUsage, Responder
from .model_capabilities import (
    CommandMetadata,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from .deterministic_responder import DeterministicResponder
from .ensemble_responder import EnsembleResponder
from .rate_limit import OllamaQuota, ProviderQuota, RateLimitedResponder, SemaphorePool
from .token_count import CLAUDE_FACTOR, TOKENIZER_NAME, count_tokens
from .command_line.responder import CommandLineResponder
from .ollama.responder import OllamaResponder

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

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/__init__.py`.

### Content assertions

- `grep -c '^from \.' src/substrate/language_models/__init__.py` prints `9`.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib, substrate.language_models as p; g = {'exceptions': 'ContextLengthUnknown IntrospectionUnavailable ProviderRateLimited ProviderStatusError', 'model_call': 'ModelRequest ModelResponse ModelUsage Responder', 'model_capabilities': 'CommandMetadata ModelIntrospection StreamingResponder ToolCallingResponder VisionCapable', 'deterministic_responder': 'DeterministicResponder', 'ensemble_responder': 'EnsembleResponder', 'rate_limit': 'OllamaQuota ProviderQuota RateLimitedResponder SemaphorePool', 'token_count': 'CLAUDE_FACTOR TOKENIZER_NAME count_tokens', 'command_line.responder': 'CommandLineResponder', 'ollama.responder': 'OllamaResponder'}; d = {n: m for m, ns in g.items() for n in ns.split()}; assert len(p.__all__) == 24 == len(set(p.__all__)) == len(d) and set(p.__all__) == set(d); assert all(getattr(p, k) is getattr(importlib.import_module('substrate.language_models.' + d[k]), k) for k in p.__all__)"` returns 0: every name in `__all__` is the object of the module it is imported from.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models tests/agents/test_token_count.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.language_models` states its 24 public names in `__all__`, each imported from the module that defines it, and every command above returns 0.

## notes

- Inventory instance M1, the new package's statement (the old `models/__init__.py`, instance E1, is card 390's); the plan's pass-1 rule, "A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`", and the trio and httpx form the plan names.
- `joined_prompt` and `parse_retry_after` are helpers the adapters share; importers keep taking them from `model_call`, and the package statement leaves them out.
- The statement imports every module of the package, `token_count` among them, which imports the `tokenizers` extension; the tokenizer file itself loads on the first `count_tokens` call (`lru_cache` on `_tokenizer`), as before.
- No import cycle: no module of `language_models/` imports `substrate.language_models` by its absolute name, and the subpackage modules import `..model_call`, which the second import line has already loaded.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
