# Sprint 389 — the ollama and command_line packages state their parts

```yaml
---
id: 389
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package statements). Written against substrate `fbddbee4` as cards 373 and 383–387 leave it.

## scope

Replace the content of `src/substrate/language_models/ollama/__init__.py` (from 383, the connection's five functions) and `src/substrate/language_models/command_line/__init__.py` (from 373, `HarnessStreamError` only) with statements of each subpackage's public parts, now that every module has moved in. The property to check: each `__all__` lists the public names of the subpackage's modules, and each name is the object its module defines.

## prerequisites

- 373, 383, 384, 385, 386, 387

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/language_models/ollama/__init__.py` (19 lines, from 383)
- `src/substrate/language_models/command_line/__init__.py` (7 lines, from 373)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Each docstring line stays as cards 383 and 373 wrote it.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/language_models/ollama/__init__.py`
- `src/substrate/language_models/command_line/__init__.py`

### Steps

1. Replace the whole content of `src/substrate/language_models/ollama/__init__.py` with exactly this:

```python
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
    "ollama_think_field",
    "is_ollama_cloud_model",
    "ollama_base_url",
    "post_chat",
    "show_model",
    "stream_chat",
    "context_tokens",
    "vision_capable",
]
```

2. Replace the whole content of `src/substrate/language_models/command_line/__init__.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command-line adapter: a model's own program run as a Responder, and its stream parsers."""

from .exceptions import HarnessStreamError
from .responder import CommandLineResponder
from .stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    STREAM_FORMATS,
    StreamItem,
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)

__all__ = [
    "CommandLineResponder",
    "HarnessStreamError",
    "CLAUDE_STREAM_JSON",
    "CODEX_JSON",
    "CURSOR_STREAM_JSON",
    "STREAM_FORMATS",
    "StreamItem",
    "StreamReply",
    "StreamText",
    "StreamThinking",
    "StreamToolCall",
    "StreamToolResult",
    "StreamUsage",
    "parser_for",
]
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/ollama/__init__.py src/substrate/language_models/command_line/__init__.py`.

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import importlib, substrate.language_models.ollama as o, substrate.language_models.command_line as c; go = {'connection': 'is_ollama_cloud_model ollama_base_url post_chat show_model stream_chat', 'introspection': 'context_tokens vision_capable', 'responder': 'OllamaResponder ToolStreamEvent ollama_think_field'}; gc = {'exceptions': 'HarnessStreamError', 'responder': 'CommandLineResponder', 'stream_parsers': 'CLAUDE_STREAM_JSON CODEX_JSON CURSOR_STREAM_JSON STREAM_FORMATS StreamItem StreamReply StreamText StreamThinking StreamToolCall StreamToolResult StreamUsage parser_for'}; do_ = {n: m for m, ns in go.items() for n in ns.split()}; dc = {n: m for m, ns in gc.items() for n in ns.split()}; assert len(o.__all__) == 10 == len(do_) and set(o.__all__) == set(do_); assert len(c.__all__) == 14 == len(dc) and set(c.__all__) == set(dc); assert all(getattr(o, k) is getattr(importlib.import_module('substrate.language_models.ollama.' + do_[k]), k) for k in o.__all__); assert all(getattr(c, k) is getattr(importlib.import_module('substrate.language_models.command_line.' + dc[k]), k) for k in c.__all__)"` returns 0: every name in each `__all__` is the object of the module it is imported from.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/ollama/__init__.py src/substrate/language_models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/ollama/__init__.py src/substrate/language_models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/ollama/__init__.py src/substrate/language_models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both subpackages state their public names in `__all__`, each imported from the module that defines it, and every command above returns 0.

## notes

- Inventory instance M1, the new subpackages' statements. The old `ollama/__init__.py` and `command_line/__init__.py`, which hold only the licence header (instances E2, E3), are card 391's.
- `command_line/responder.py` imports `.stream_parsers` inside its methods, and `stream_parsers.py` imports nothing from `responder`, so the statement's order has no cycle.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
