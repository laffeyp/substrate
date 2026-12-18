---
id: 178
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 178 — the ollama and models package faces

## scope

Finish `src/substrate/models/ollama/__init__.py` and `src/substrate/models/__init__.py`: each imports the public names its own modules define, lists them in `__all__`, and opens with one plain sentence.

## prerequisites

- 171, 172, 173 (put the four error classes the `models` face imports in `models/exceptions.py`)
- 177 (finishes `models/ollama/introspection.py` and `responder.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/__init__.py`
- `src/substrate/models/ollama/__init__.py`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/model_call.py`
- `src/substrate/models/model_capabilities.py`
- `src/substrate/models/ollama/connection.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module of `models/` imports a `substrate` package outside `models/`, so the faces close no cycle.
- Every import path that works before the card works after it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/__init__.py`
- `src/substrate/models/__init__.py`

### Edits

**`src/substrate/models/ollama/__init__.py`**, whole file, lines 1–2. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Ollama adapter: its Responder, its HTTP connection and its model introspection."""

from .connection import (
    is_ollama_cloud_model,
    ollama_base_url,
    post_chat,
    show_model,
    stream_chat,
)
from .introspection import context_tokens, vision_capable
from .responder import OllamaResponder, ToolStreamEvent, ollama_think_field

__all__ = [
    "OllamaResponder",
    "ToolStreamEvent",
    "context_tokens",
    "is_ollama_cloud_model",
    "ollama_base_url",
    "ollama_think_field",
    "post_chat",
    "show_model",
    "stream_chat",
    "vision_capable",
]
```

**`src/substrate/models/__init__.py`**, lines 3–6. Old:

```
"""substrate.agents: the library a model-calling program is built from."""


# NOTE: in here, what is the above comment? we are in /models - Because I'm unclear what this does..
```

New:

```
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

# NOTE: in here, what is the above comment? we are in /models - Because I'm unclear what this does..
```

**`src/substrate/models/__init__.py`**, line 10 before the edit above, the last line of the file. Old:

```
# else. Right? It's not clear how it's organized in here or named.
```

New:

```
# else. Right? It's not clear how it's organized in here or named.

from .deterministic_responder import DeterministicResponder
from .ensemble_responder import EnsembleResponder
from .exceptions import (
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ProviderRateLimited,
    ProviderStatusError,
)
from .model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    Responder,
    joined_prompt,
    parse_retry_after,
)
from .model_capabilities import (
    CommandMetadata,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from .rate_limit import OllamaQuota, ProviderQuota, RateLimitedResponder, SemaphorePool
from .token_count import CLAUDE_FACTOR, TOKENIZER_NAME, count_tokens

__all__ = [
    "CLAUDE_FACTOR",
    "TOKENIZER_NAME",
    "CommandMetadata",
    "ContextLengthUnknown",
    "DeterministicResponder",
    "EnsembleResponder",
    "IntrospectionUnavailable",
    "ModelIntrospection",
    "ModelRequest",
    "ModelResponse",
    "ModelUsage",
    "OllamaQuota",
    "ProviderQuota",
    "ProviderRateLimited",
    "ProviderStatusError",
    "RateLimitedResponder",
    "Responder",
    "SemaphorePool",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
    "count_tokens",
    "joined_prompt",
    "parse_retry_after",
]
```

### Content assertions

- `sh -c '! grep -q "substrate.agents" src/substrate/models/__init__.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models as m, substrate.models.ollama as o; assert all(hasattr(p, n) for p in (m, o) for n in p.__all__)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/__init__.py src/substrate/models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/__init__.py src/substrate/models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/ollama/__init__.py src/substrate/models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/__init__.py src/substrate/models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/ollama/__init__.py or models/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models tests/agents/test_token_count.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both packages import and list their public names, and the checks above exit 0.

## notes

The `NOTE` comment asks two things: what the old docstring meant, which this card answers, and that the package be named for language models, which the plan does in pass 5 (comment 20). The comment stays until that pass. The names of `command_line/` and `ollama/` are stated by those packages' own faces. `connection.py`'s `httpx` imports stay inside its functions, so neither face imports `httpx`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
