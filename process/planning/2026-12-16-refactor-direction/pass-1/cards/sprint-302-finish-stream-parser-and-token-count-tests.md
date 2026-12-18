---
id: 302
status: pending
phase: 1
pass_kind: docs
---

# Sprint 302 — finish the stream-parser and token-count tests

## scope

Finish `tests/agents/models/test_stream_parsers.py` and `tests/agents/test_token_count.py`: each opens with one plain sentence that says what the module tests, and the first imports `HarnessStreamError` from `substrate.models.command_line.exceptions`, its home in the form. No other line changes.

## prerequisites

- 175 (creates `src/substrate/models/command_line/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/command_line/exceptions.py`
- `tests/agents/models/test_stream_parsers.py`
- `tests/agents/test_token_count.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_stream_parsers.py`
- `tests/agents/test_token_count.py`

### Edits

**`tests/agents/models/test_stream_parsers.py`**, lines 3–8. Old:

```
"""K283: reading a harness driver's stream (session vocabulary § Q).

The fixtures are real streams from 2026-10-10: each CLI, with the flags Substrate uses, was asked
to "Create a file named a.txt containing ok, then run the shell command: ls. Then reply done."
`codex-tools-off.jsonl` is Codex with its shell features disabled, which still wrote the file.
"""
```

New:

```
"""Tests the Claude, Codex and Cursor stream parsers and the time limit on a streaming call."""
```

**`tests/agents/models/test_stream_parsers.py`**, lines 23–34 before the edit above. Old:

```
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    ClaudeStreamParser,
    HarnessStreamError,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
```

New:

```
from substrate.models.command_line.exceptions import HarnessStreamError
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    ClaudeStreamParser,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
```

**`tests/agents/test_token_count.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the token counts of the Claude tokenizer on fixed texts, and the Claude factor."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF 'from substrate.models.command_line.exceptions import HarnessStreamError' tests/agents/models/test_stream_parsers.py`
- `sh -c '! grep -qxF "    HarnessStreamError," tests/agents/models/test_stream_parsers.py'`
- `grep -qxF '"""Tests the Claude, Codex and Cursor stream parsers and the time limit on a streaming call."""' tests/agents/models/test_stream_parsers.py`
- `grep -qxF '"""Tests the token counts of the Claude tokenizer on fixed texts, and the Claude factor."""' tests/agents/test_token_count.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_stream_parsers.py tests/agents/test_token_count.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_stream_parsers.py tests/agents/test_token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_stream_parsers.py tests/agents/test_token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_stream_parsers.py tests/agents/test_token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_stream_parsers.py tests/agents/test_token_count.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. The three live harness runs at the end of `test_stream_parsers.py` skip unless `SUBSTRATE_LIVE_DRIVER_TESTS=1`; the builder leaves it unset.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
