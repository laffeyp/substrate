---
id: 171
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 171 — ProviderStatusError moves to the models errors module; model_call finished

## scope

Create `src/substrate/models/exceptions.py` and move `ProviderStatusError` into it from `src/substrate/models/model_call.py`. `model_call.py` imports the class, still offers it at the old path, and opens with one plain sentence.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/model_call.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The class keeps its name, base, constructor and message, and is defined once.
- `substrate.models.model_call.ProviderStatusError` keeps working and is the class in `exceptions.py`.

## artifact contract

### Files created

- `src/substrate/models/exceptions.py`

### Files modified

- `src/substrate/models/model_call.py`

### Edits

**`src/substrate/models/exceptions.py`**, new file, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors the language-model adapters raise."""

from __future__ import annotations


class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body
```

**`src/substrate/models/model_call.py`**, lines 2–8. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from typing import Protocol, runtime_checkable

from msgspec import Struct
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""A model call's request, response and usage, and the Responder protocol that answers one."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from msgspec import Struct

from .exceptions import ProviderStatusError as ProviderStatusError
```

**`src/substrate/models/model_call.py`**, lines 36–47 before the edit above. Old:

```
    async def respond(self, request: ModelRequest) -> ModelResponse: ...


class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


def parse_retry_after(header: str | None) -> float | None:
```

New:

```
    async def respond(self, request: ModelRequest) -> ModelResponse: ...


def parse_retry_after(header: str | None) -> float | None:
```

### Content assertions

- `test "$(grep -rc '^class ProviderStatusError' src/substrate/models --include='*.py' | awk -F: '{n+=$2} END {print n}')" -eq 1`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.exceptions as e, substrate.models.model_call as m; assert m.ProviderStatusError is e.ProviderStatusError"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/exceptions.py src/substrate/models/model_call.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/exceptions.py src/substrate/models/model_call.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/exceptions.py src/substrate/models/model_call.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/exceptions.py src/substrate/models/model_call.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/exceptions.py or models/model_call.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_rate_limit.py tests/agents/models/test_model_request.py tests/agents/models/test_responder_protocol.py tests/agents/models/test_respond_seam.py tests/agents/models/test_metering.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`ProviderStatusError` is defined once, in `models/exceptions.py`, and the checks above exit 0.

## notes

The class keeps the base `RuntimeError` because `models/` is outside the library's error hierarchy (form, "Errors of the pass-5 packages"). Cards 172 and 173 move the other three classes into the same module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
