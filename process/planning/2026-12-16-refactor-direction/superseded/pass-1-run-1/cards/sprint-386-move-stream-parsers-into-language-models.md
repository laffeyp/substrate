# Sprint 386 — move the stream parsers into language_models

```yaml
---
id: 386
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 373 and 374 leave it.

## scope

Move `src/substrate/models/command_line/stream_parsers.py` to `src/substrate/language_models/command_line/stream_parsers.py`, replace its 14-line docstring with one sentence, and take `HarnessStreamError` from the sibling `.exceptions`. The old path becomes a module that re-exports the module's thirteen `__all__` names and `ClaudeStreamParser`. The property to check: those fourteen names are the same objects at both paths.

## prerequisites

- 373, 374

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/command_line/stream_parsers.py` (316 lines, as card 374 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No class or function body changes; `__all__` stays as it is.
- `src/substrate/models/command_line/responder.py`, which imports `STREAM_FORMATS`, `StreamReply` and `parser_for` from `.stream_parsers`, keeps working through the re-export, and its `isinstance(item, StreamReply)` sees the one class.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/command_line/stream_parsers.py`

### Files modified

- `src/substrate/models/command_line/stream_parsers.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/command_line/stream_parsers.py src/substrate/language_models/command_line/stream_parsers.py`.
2. In `src/substrate/language_models/command_line/stream_parsers.py`, replace lines 3–16 (the docstring that begins `"""Reading a harness driver's event stream (session vocabulary § Q).` and ends with a line holding only `"""`) with this one line:

```python
"""Parsers for the JSON-lines event streams of Claude Code, Codex and cursor-agent."""
```

3. In the same file, replace the exceptions import (line 11 after step 2).

   Old:

```python
from ...language_models.command_line.exceptions import HarnessStreamError
```

   New:

```python
from .exceptions import HarnessStreamError
```

4. Create `src/substrate/models/command_line/stream_parsers.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.command_line.stream_parsers` at its old path."""

from ...language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    STREAM_FORMATS,
    ClaudeStreamParser,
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
    "CLAUDE_STREAM_JSON",
    "CODEX_JSON",
    "CURSOR_STREAM_JSON",
    "STREAM_FORMATS",
    "ClaudeStreamParser",
    "HarnessStreamError",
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

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/command_line/stream_parsers.py src/substrate/models/command_line/stream_parsers.py`.

### Content assertions

- `sh -c "! grep -qE '§|evidence-2026|2026-10-10' src/substrate/language_models/command_line/stream_parsers.py"` returns 0.
- `grep -c '^from \.exceptions import HarnessStreamError$' src/substrate/language_models/command_line/stream_parsers.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.command_line.stream_parsers as o, substrate.language_models.command_line.stream_parsers as n; assert len(o.__all__) == 14 and all(getattr(o, k) is getattr(n, k) for k in o.__all__) and len(n.__all__) == 13"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/command_line/stream_parsers.py src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/command_line/stream_parsers.py src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/command_line/stream_parsers.py src/substrate/models/command_line/stream_parsers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`stream_parsers.py` lives in `language_models/command_line/` with a one-sentence description, the old path re-exports fourteen names, and every command above returns 0.

## notes

- Inventory instances D3 (the docstring cites `§ Q` and names `substrate-ui/process/planning/evidence-2026-10-10-harness-streams/`, which does not exist) and M1, for this module.
- `ClaudeStreamParser` is not in the module's `__all__` but `tests/agents/models/test_stream_parsers.py` imports it from the old path, so the re-export names it (inventory I-5).
- The harness versions and flags the old docstring named are history (deck chunk 1, Settled 9).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
