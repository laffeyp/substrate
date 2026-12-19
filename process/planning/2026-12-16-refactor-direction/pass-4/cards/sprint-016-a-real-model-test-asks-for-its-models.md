---
id: 016
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 016 — a real-model test asks for its models in one place

## scope

`tests/support/ollama_models.py` is created. Its one function, `require_models`, skips a test when Ollama cannot be reached or a model the test names is absent. It is the check of `_require` in `tests/examples/test_real_model_demos.py`, for the real-model tests of the new examples to share.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_real_model_demos.py`, lines 28–42
- `src/substrate/models/ollama/connection.py`, `ollama_base_url` and `show_model`

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The two skip texts are those of `_require`.
- No existing test changes.

## artifact contract

### Files created

- `tests/support/ollama_models.py`

### Files modified

- none

### Edits

**`tests/support/ollama_models.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Skips a real-model test when Ollama cannot be reached or lacks a model the test names."""

from __future__ import annotations

import httpx
import pytest

from substrate.models.ollama.connection import ollama_base_url


def require_models(*models: str) -> None:
    try:
        listing = httpx.get(f"{ollama_base_url()}/v1/models", timeout=4).json()
    except (httpx.HTTPError, ValueError) as exc:
        pytest.skip(f"real-model demo skipped — Ollama not reachable ({type(exc).__name__})")
    present = {model["id"] for model in listing.get("data") or []}
    missing = [model for model in models if model not in present]
    if missing:
        pytest.skip(f"real-model demo skipped — model(s) absent: {', '.join(missing)}")
```

### Content assertions

- `sh -c '! grep -n "11434" tests/support/ollama_models.py'`
- An Ollama that cannot be reached skips:

```
OLLAMA_BASE_URL=http://127.0.0.1:9 uv run --locked --extra dev --python 3.12 python -c '
import pytest
from tests.support.ollama_models import require_models
with pytest.raises(pytest.skip.Exception, match="Ollama not reachable .ConnectError."):
    require_models("llama3.2:1b")
'
```

- An absent model skips and is named, and a present one is not:

```
uv run --locked --extra dev --python 3.12 python -c '
from unittest.mock import patch
import httpx, pytest
from tests.support.ollama_models import require_models
with patch("httpx.get", return_value=httpx.Response(200, json={"data": [{"id": "a:1b"}]})):
    require_models("a:1b")
    with pytest.raises(pytest.skip.Exception, match="absent: b:7b$"):
        require_models("a:1b", "b:7b")
with patch("httpx.get", return_value=httpx.Response(200, json={"data": None})):
    with pytest.raises(pytest.skip.Exception, match="absent: a:1b$"):
        require_models("a:1b")
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/ollama_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/ollama_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the two assertions that run the function are the check.

## rules

- 7: a helper that several test folders share is in `tests/support/`, in a module named for what it holds.
- 9: `httpx` is imported at the top, because `dev`, which every test run installs, holds it.
- 12: `ollama_base_url` gives the server's address, and the two errors caught are those `show_model` beside it catches.
- 19: the errors are named, and the `try` holds the one line that can raise them.

## done criteria

A real-model test calls `require_models("llama3.2:1b")` first, and is skipped with the reason when that model cannot answer.

## notes

Three things differ from `_require`:

- The address is `ollama_base_url()`, so `OLLAMA_BASE_URL` is followed. `OllamaResponder` follows it too, so the check asks the server the test will use. Without the variable the address is the same, `http://localhost:11434/v1/models`.
- `except Exception` becomes the two kinds of failure that mean no usable answer: httpx's own, a refused connection and a timeout among them, and a reply that is not JSON. A reply of some other shape is now an error and not a skip.
- A server that lists no model as `"data": null` gives "model(s) absent" and names them, where `_require` gave "not reachable (TypeError)".

Conversations, loops and references import the function. `_require` stays in the old test until the closing group removes that file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
