---
id: 172
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 172 — the introspection errors move to the models errors module; model_capabilities finished

## scope

Move `IntrospectionUnavailable` and `ContextLengthUnknown` from `src/substrate/models/model_capabilities.py` into `src/substrate/models/exceptions.py`. `model_capabilities.py` imports both, still offers them at the old path, and opens with one plain sentence.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/model_capabilities.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each class keeps its name and base, and is defined once.
- Both keep importing from `substrate.models.model_capabilities`, the path substrate-ui uses.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/exceptions.py`
- `src/substrate/models/model_capabilities.py`

### Edits

**`src/substrate/models/exceptions.py`**, lines 5–8 as card 171 leaves it. Old:

```
from __future__ import annotations


class ProviderStatusError(RuntimeError):
```

New:

```
from __future__ import annotations


class IntrospectionUnavailable(Exception):
    pass


class ContextLengthUnknown(Exception):
    pass


class ProviderStatusError(RuntimeError):
```

**`src/substrate/models/model_capabilities.py`**, lines 2–21. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from .model_call import ModelUsage


class IntrospectionUnavailable(Exception):
    pass


class ContextLengthUnknown(Exception):
    pass


@runtime_checkable
class ToolCallingResponder(Protocol):
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Protocols a Responder may also meet: tools, streaming, metadata, introspection and vision."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from .exceptions import ContextLengthUnknown as ContextLengthUnknown
from .exceptions import IntrospectionUnavailable as IntrospectionUnavailable
from .model_call import ModelUsage


@runtime_checkable
class ToolCallingResponder(Protocol):
```

### Content assertions

- `test "$(grep -rcE '^class (IntrospectionUnavailable|ContextLengthUnknown)' src/substrate/models --include='*.py' | awk -F: '{n+=$2} END {print n}')" -eq 2`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.exceptions as e, substrate.models.model_capabilities as c; assert c.ContextLengthUnknown is e.ContextLengthUnknown and c.IntrospectionUnavailable is e.IntrospectionUnavailable"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/exceptions.py src/substrate/models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/exceptions.py src/substrate/models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/exceptions.py src/substrate/models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/exceptions.py src/substrate/models/model_capabilities.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/exceptions.py or models/model_capabilities.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both classes are defined once, in `models/exceptions.py`, the old path returns them, and the checks above exit 0.

## notes

substrate-ui imports both names from `substrate.models.model_capabilities` (`topologies/session/model_drivers/context_window.py`, `tests/orchestration/drivers/test_context_tokens_cache.py`), so the two `as` re-exports stay until pass 6. `N818` is ignored for `models/exceptions.py` in `ruff-form.toml`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
