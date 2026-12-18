---
id: 175
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 175 — the command-line errors module, and stream_parsers

## scope

Create `src/substrate/models/command_line/exceptions.py` with `HarnessStreamError`, and finish `src/substrate/models/command_line/stream_parsers.py`: it takes that class from the new module, still offers it through its `__all__`, and opens with one plain sentence.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/command_line/stream_parsers.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `HarnessStreamError` keeps its name and base, and keeps importing from `substrate.models.command_line.stream_parsers`.

## artifact contract

### Files created

- `src/substrate/models/command_line/exceptions.py`

### Files modified

- `src/substrate/models/command_line/stream_parsers.py`

### Edits

**`src/substrate/models/command_line/exceptions.py`**, new file, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error the command-line adapter raises when a harness stream reports a failure."""

from __future__ import annotations


class HarnessStreamError(RuntimeError):
    pass
```

**`src/substrate/models/command_line/stream_parsers.py`**, lines 3–24. Old:

```
"""Reading a harness driver's event stream (session vocabulary § Q).

A harness CLI (Claude Code, Codex, cursor-agent) runs its own agent loop and, asked for a stream,
prints one JSON object per line as it works. Each parser here turns those lines into four items:
a tool call starting, its result, the final reply text, and the call's token counts. The model step
writes the first two as `HarnessToolCall` / `HarnessToolResult` and takes the last
two as the reply and its usage.

The formats were read from real runs on 2026-10-10 (`substrate-ui/process/planning/evidence-2026-
10-10-harness-streams/`): Claude Code 2.1.296 `--output-format stream-json --verbose`, Codex 0.157.0
`exec --json`, cursor-agent 2026.09.23 `--output-format stream-json`. Fields a stream carries for
dollar estimates or rate limits are never read: Substrate tracks tokens and time, not money.
A line that is not a JSON object (Codex prints "Reading additional input from stdin...") is skipped.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Final


```

New:

```
"""Parsers for the JSON-lines event streams of Claude Code, Codex and cursor-agent."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Final

from .exceptions import HarnessStreamError


```

Both blocks end with the two blank lines above `@dataclass(frozen=True)` and `class StreamToolCall:`.

**`src/substrate/models/command_line/stream_parsers.py`**, lines 68–75 before the edit above. Old:

```
CURSOR_STREAM_JSON: Final[str] = "cursor-stream-json"


class HarnessStreamError(RuntimeError):
    pass


def _text(content: Any) -> str:
```

New:

```
CURSOR_STREAM_JSON: Final[str] = "cursor-stream-json"


def _text(content: Any) -> str:
```

`__all__` at the end of the file keeps `"HarnessStreamError"`.

### Content assertions

- `sh -c '! grep -q "^class HarnessStreamError" src/substrate/models/command_line/stream_parsers.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.command_line.exceptions as e, substrate.models.command_line.stream_parsers as s; assert s.HarnessStreamError is e.HarnessStreamError"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/command_line/exceptions.py src/substrate/models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/command_line/exceptions.py src/substrate/models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/command_line/exceptions.py src/substrate/models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/command_line/exceptions.py src/substrate/models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/command_line/exceptions.py or models/command_line/stream_parsers.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_stream_parsers.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`HarnessStreamError` is defined only in `command_line/exceptions.py`, and the checks above exit 0.

## notes

`HarnessStreamError` keeps the base `RuntimeError` (form, "Errors of the pass-5 packages").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
