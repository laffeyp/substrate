---
id: 177
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 177 — finish the Ollama introspection and Responder modules

## scope

Finish `src/substrate/models/ollama/introspection.py` and `src/substrate/models/ollama/responder.py`: each opens with one plain sentence, and `introspection.py` imports `ContextLengthUnknown` from the module that defines it.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py`)
- 172 (makes `model_capabilities.ContextLengthUnknown`, which the tests catch, that same class)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/ollama/introspection.py`
- `src/substrate/models/ollama/responder.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `responder.py` changes only its docstring.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/introspection.py`
- `src/substrate/models/ollama/responder.py`

### Edits

**`src/substrate/models/ollama/introspection.py`**, lines 2–7. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from ..model_capabilities import ContextLengthUnknown
from .connection import show_model
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""What an Ollama model reports about itself: its context length and whether it reads images."""

from __future__ import annotations

from ..exceptions import ContextLengthUnknown
from .connection import show_model
```

**`src/substrate/models/ollama/responder.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""The Responder for a model served by Ollama, with tool calls, streaming and thinking."""

from __future__ import annotations
```

### Content assertions

- `grep -qx 'from ..exceptions import ContextLengthUnknown' src/substrate/models/ollama/introspection.py`
- `grep -qxF '"""The Responder for a model served by Ollama, with tool calls, streaming and thinking."""' src/substrate/models/ollama/responder.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/introspection.py src/substrate/models/ollama/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/introspection.py src/substrate/models/ollama/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/ollama/introspection.py src/substrate/models/ollama/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/introspection.py src/substrate/models/ollama/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/ollama/introspection.py or models/ollama/responder.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py tests/agents/models/test_metadata_probes.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both modules open with their one sentence, `introspection.py` imports the error from `models/exceptions.py`, and the checks above exit 0.

## notes

`models/ollama/connection.py` is in card 192.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
