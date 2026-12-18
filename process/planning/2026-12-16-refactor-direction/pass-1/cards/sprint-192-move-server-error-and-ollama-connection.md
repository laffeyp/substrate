---
id: 192
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 192 — _ServerError moves to the ollama errors module; connection finished

## scope

Create `src/substrate/models/ollama/exceptions.py`, move `_ServerError` into it from `src/substrate/models/ollama/connection.py`, and finish `connection.py`: it imports each error class from the module that defines it and opens with one plain sentence. Its three `import httpx` lines stay inside their functions.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py` with `ProviderStatusError`)
- 172 (moves `IntrospectionUnavailable` there)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/ollama/connection.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `_ServerError` keeps its name, base, constructor and message, and is defined once.
- `connection.py` keeps `import asyncio` at its top: `tests/agents/models/test_ollama_connection.py` patches `substrate.models.ollama.connection.asyncio.sleep`.
- `httpx` is imported when a function runs, not when the module loads: `tests/agents/models/test_ollama_context_tokens.py` puts a fake `httpx` in `sys.modules` after the module is loaded.

## artifact contract

### Files created

- `src/substrate/models/ollama/exceptions.py`

### Files modified

- `src/substrate/models/ollama/connection.py`

### Edits

**`src/substrate/models/ollama/exceptions.py`**, new file, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error the Ollama connection raises inside itself when the server fails."""

from __future__ import annotations


class _ServerError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status} body={body!r}")
```

**`src/substrate/models/ollama/connection.py`**, lines 2–12. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator, Mapping

from ..model_call import ProviderStatusError, parse_retry_after
from ..model_capabilities import IntrospectionUnavailable
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""HTTP calls to an Ollama server: chat, retried with back-off, and one model's details."""

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator, Mapping

from ..exceptions import IntrospectionUnavailable, ProviderStatusError
from ..model_call import parse_retry_after
from .exceptions import _ServerError
```

**`src/substrate/models/ollama/connection.py`**, lines 25–33 before the edit above. Old:

```
_LONGEST_WAIT = 60.0


class _ServerError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status} body={body!r}")


def _check_status(model: str, status: int, headers: Mapping[str, str], body: str) -> None:
```

New:

```
_LONGEST_WAIT = 60.0


def _check_status(model: str, status: int, headers: Mapping[str, str], body: str) -> None:
```

### Content assertions

- `test "$(grep -rc '^class _ServerError' src/substrate/models --include='*.py' | awk -F: '{n+=$2} END {print n}')" -eq 1`
- `grep -qx 'import asyncio' src/substrate/models/ollama/connection.py`
- `test "$(grep -c '^    import httpx$' src/substrate/models/ollama/connection.py)" -eq 3`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/exceptions.py src/substrate/models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/exceptions.py src/substrate/models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/ollama/exceptions.py src/substrate/models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/exceptions.py src/substrate/models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/ollama/exceptions.py or models/ollama/connection.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`_ServerError` is defined once, in `models/ollama/exceptions.py`, `connection.py` imports every error from its home, and the checks above exit 0.

## notes

This card finishes `connection.py`. `pyproject.toml` declares `httpx` only in the `dev` and `openai-compat` extras, so the package must load without it; the form keeps the three imports inside their functions, and `ruff-form.toml` ignores `PLC0415` for this file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
