---
id: 176
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 176 — finish the command-line Responder and its package face

## scope

Finish `src/substrate/models/command_line/responder.py` and `src/substrate/models/command_line/__init__.py`: the Responder's imports all sit at the module top, the package states its public names in `__all__`, and each file opens with one plain sentence.

## prerequisites

- 175 (creates `src/substrate/models/command_line/exceptions.py` and finishes `stream_parsers.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/command_line/responder.py`
- `src/substrate/models/command_line/stream_parsers.py`
- `src/substrate/models/command_line/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `CommandLineResponder` keeps every method, argument and message.
- `stream_parsers.py` does not import `responder.py`, so the top-level import closes no cycle.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/command_line/responder.py`
- `src/substrate/models/command_line/__init__.py`

### Edits

Every line number below is the number before any edit of this card.

**`src/substrate/models/command_line/responder.py`**, lines 2–11. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Awaitable
from pathlib import Path
from typing import Any

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""The Responder that runs a model's command-line program and reads the reply it prints."""

from __future__ import annotations

import asyncio
import errno
import os
import shutil
import signal
from collections.abc import AsyncIterator, Awaitable
from pathlib import Path
from typing import Any

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
from .stream_parsers import STREAM_FORMATS, StreamReply, parser_for
```

**Lines 37–40.** Old:

```
        if stream_format is not None:
            from .stream_parsers import STREAM_FORMATS

            if stream_format not in STREAM_FORMATS:
```

New:

```
        if stream_format is not None:
            if stream_format not in STREAM_FORMATS:
```

**Lines 74–78.** Old:

```
    def _spawnable(self, argv: list[str]) -> list[str]:
        import errno
        import shutil

        if self._cwd is not None and not Path(self._cwd).is_dir():
```

New:

```
    def _spawnable(self, argv: list[str]) -> list[str]:
        if self._cwd is not None and not Path(self._cwd).is_dir():
```

**Lines 100–103.** Old:

```
    def _reply_from_stream(self, stdout: str) -> str:
        from .stream_parsers import parser_for

        if self._stream_format is None:
```

New:

```
    def _reply_from_stream(self, stdout: str) -> str:
        if self._stream_format is None:
```

**Lines 112–118.** Old:

```
    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        import asyncio as _asyncio
        import signal as _signal

        from .stream_parsers import StreamReply, parser_for

        if self._stream_format is None:
```

New:

```
    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        if self._stream_format is None:
```

**Lines 201–213.** Old:

```
    async def arespond(self, prompt: str, *, system: str = "") -> str:
        import asyncio as _asyncio

        if self._stream_format is not None:
            from .stream_parsers import StreamReply

            async for item in self.astream(prompt, system=system):
                if isinstance(item, StreamReply):
                    return item.text
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        import signal as _signal

        argv, stdin_text = self._call(prompt, system)
```

New:

```
    async def arespond(self, prompt: str, *, system: str = "") -> str:
        if self._stream_format is not None:
            async for item in self.astream(prompt, system=system):
                if isinstance(item, StreamReply):
                    return item.text
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        argv, stdin_text = self._call(prompt, system)
```

**The two local aliases.** After the edits above, `_asyncio` and `_signal` no longer exist. Replace every remaining `_asyncio.` with `asyncio.` and every remaining `_signal.` with `signal.` (`Edit` with `replace_all`). The lines they stand on, in full:

```
122        proc = await _asyncio.create_subprocess_exec(
124            stdin=_asyncio.subprocess.PIPE,
125            stdout=_asyncio.subprocess.PIPE,
126            stderr=_asyncio.subprocess.PIPE,
134        stderr_task = _asyncio.ensure_future(proc.stderr.read())
135        writer_task: _asyncio.Task[None] | None = None
148            writer_task = _asyncio.ensure_future(_feed())
149        loop = _asyncio.get_running_loop()
154            return await _asyncio.wait_for(awaitable, remaining)
170        except (TimeoutError, _asyncio.TimeoutError):
177                    os.killpg(proc.pid, _signal.SIGKILL)
183                except _asyncio.CancelledError:
190                except _asyncio.CancelledError:
214        proc = await _asyncio.create_subprocess_exec(
216            stdin=_asyncio.subprocess.PIPE,
217            stdout=_asyncio.subprocess.PIPE,
218            stderr=_asyncio.subprocess.PIPE,
227                os.killpg(proc.pid, _signal.SIGKILL)
232            except _asyncio.CancelledError:
236            stdout, stderr = await _asyncio.wait_for(
239        except (TimeoutError, _asyncio.TimeoutError):
244        except _asyncio.CancelledError:
```

Each new line is the same line with the leading underscore of the alias dropped; nothing else on it changes.

**`src/substrate/models/command_line/__init__.py`**, whole file, lines 1–2. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command-line adapter: a model's own program run as a Responder, and its stream parsers."""

from .exceptions import HarnessStreamError
from .responder import CommandLineResponder
from .stream_parsers import (
    CLAUDE_STREAM_JSON,
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
)

__all__ = [
    "CLAUDE_STREAM_JSON",
    "CommandLineResponder",
    "HarnessStreamError",
    "StreamReply",
    "StreamText",
    "StreamThinking",
    "StreamToolCall",
    "StreamToolResult",
    "StreamUsage",
]
```

### Content assertions

- `sh -c '! grep -qE "_asyncio|_signal" src/substrate/models/command_line/responder.py'`
- `sh -c '! grep -qE "^ +(import|from) " src/substrate/models/command_line/responder.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.command_line as p; assert all(hasattr(p, n) for n in p.__all__)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/command_line/responder.py src/substrate/models/command_line/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/command_line/responder.py src/substrate/models/command_line/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/command_line/responder.py src/substrate/models/command_line/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/command_line/responder.py src/substrate/models/command_line/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/command_line/responder.py or models/command_line/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_stream_parsers.py tests/agents/models/test_system_channel_requests.py tests/agents/models/test_respond_seam.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

No import sits inside a function of `responder.py`, the package lists its names, and the checks above exit 0.

## notes

The form lists these imports under `PLC0415` ("`models/command_line/responder.py` lines 38, 101, 116, 205 … and 75–76, 113–114, 202, 211"). No test patches an attribute of `responder.py`. The face names the eight names substrate-ui and `testing_support/` import and the package's own error. `CODEX_JSON`, `CURSOR_STREAM_JSON`, `STREAM_FORMATS`, `StreamItem` and `parser_for` have no importer outside the package but tests, and stay at `stream_parsers`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
