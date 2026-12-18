# Sprint 391 — the old ollama and command_line __init__.py files re-export the new packages

```yaml
---
id: 391
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (the old subpackages' statements). Written against substrate `fbddbee4` as card 389 leaves it.

## scope

Replace the content of `src/substrate/models/ollama/__init__.py` and `src/substrate/models/command_line/__init__.py`, each today only the two-line licence header, with re-exports of `substrate.language_models.ollama` and `substrate.language_models.command_line`, each with an `__all__` equal to the new package's. The property to check: each old package's `__all__` equals the new one's and every name is the same object.

## prerequisites

- 389

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/__init__.py` (2 lines)
- `src/substrate/models/command_line/__init__.py` (2 lines)
- `src/substrate/language_models/ollama/__init__.py` and `src/substrate/language_models/command_line/__init__.py` (from 389)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- The old submodules in each folder are not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/__init__.py`
- `src/substrate/models/command_line/__init__.py`

### Steps

1. Replace the whole content of `src/substrate/models/ollama/__init__.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.ollama` at its old path."""

from ...language_models.ollama import (
    OllamaResponder,
    ToolStreamEvent,
    context_tokens,
    is_ollama_cloud_model,
    ollama_base_url,
    ollama_think_field,
    post_chat,
    show_model,
    stream_chat,
    vision_capable,
)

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

2. Replace the whole content of `src/substrate/models/command_line/__init__.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.command_line` at its old path."""

from ...language_models.command_line import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    STREAM_FORMATS,
    CommandLineResponder,
    HarnessStreamError,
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

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/ollama/__init__.py src/substrate/models/command_line/__init__.py`.

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.ollama as a, substrate.language_models.ollama as b, substrate.models.command_line as c, substrate.language_models.command_line as d; assert a.__all__ == b.__all__ and c.__all__ == d.__all__; assert all(getattr(a, k) is getattr(b, k) for k in a.__all__) and all(getattr(c, k) is getattr(d, k) for k in c.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/__init__.py src/substrate/models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/__init__.py src/substrate/models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/__init__.py src/substrate/models/command_line/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Neither old `__init__.py` is header-only; each re-exports its new package's names under the same `__all__`, and every command above returns 0.

## notes

- Inventory instances E2 and E3 (header-only `__init__.py`, direction 6).
- `models/ollama/` and `models/command_line/` stay packages because substrate-ui imports `substrate.models.ollama.connection`, `.ollama.responder`, `.command_line.responder` and `.command_line.stream_parsers` (inventory I-6), and a submodule path needs a package (deck chunk 1, Settled 2).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
