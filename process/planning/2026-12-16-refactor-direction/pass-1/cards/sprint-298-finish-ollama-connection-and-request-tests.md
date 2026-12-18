---
id: 298
status: pending
phase: 1
pass_kind: docs
---

# Sprint 298 — finish the Ollama connection and request tests

## scope

Finish `tests/agents/models/test_ollama_connection.py` and `tests/agents/models/test_ollama_request.py`: each opens with one plain sentence that says what the module tests, and the first imports its two error classes from `substrate.models.exceptions`, their home in the form. No other line changes.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py`)
- 172 (`model_capabilities.py` takes `IntrospectionUnavailable` from that module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `tests/agents/models/test_ollama_connection.py`
- `tests/agents/models/test_ollama_request.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test or assertion changes.
- The `monkeypatch` target `substrate.models.ollama.connection.asyncio.sleep` stays.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ollama_connection.py`
- `tests/agents/models/test_ollama_request.py`

### Edits

**`tests/agents/models/test_ollama_connection.py`**, lines 3–4. Old:

```
"""One Ollama connection (card A12): the retry policy `post_chat` and `stream_chat` share, the
typed 429/503 failure, and the single `/api/show` read, against an in-process httpx transport."""
```

New:

```
"""Tests the Ollama connection: its retries, its 429 and 503 errors, and its model show request."""
```

**`tests/agents/models/test_ollama_connection.py`**, lines 14–15 before the edit above. Old:

```
from substrate.models.model_call import ModelRequest, ProviderStatusError
from substrate.models.model_capabilities import IntrospectionUnavailable
```

New:

```
from substrate.models.exceptions import IntrospectionUnavailable, ProviderStatusError
from substrate.models.model_call import ModelRequest
```

**`tests/agents/models/test_ollama_request.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
import pytest
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests when an Ollama request carries a token cap, and that a truncated reply raises."""

import pytest
```

### Content assertions

- `grep -qxF 'from substrate.models.exceptions import IntrospectionUnavailable, ProviderStatusError' tests/agents/models/test_ollama_connection.py`
- `sh -c '! grep -q "model_capabilities" tests/agents/models/test_ollama_connection.py'`
- `grep -qxF '"""Tests the Ollama connection: its retries, its 429 and 503 errors, and its model show request."""' tests/agents/models/test_ollama_connection.py`
- `grep -qxF '"""Tests when an Ollama request carries a token cap, and that a truncated reply raises."""' tests/agents/models/test_ollama_request.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_request.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_request.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. Between cards 171 and 172, `model_capabilities.py` still defines its own `IntrospectionUnavailable`, which `ollama/connection.py` raises, so this card waits for 172.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
