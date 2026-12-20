---
id: 021
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 021 — the Ollama tests share one stand-in server

## scope

`tests/substrate_language_models/ollama/served_ollama.py` holds `serve(monkeypatch, handler)`, which answers the calls of the Ollama adapter without a network and returns the requests it saw. `test_ollama_connection.py`, which had it as `_serve`, imports it.

## prerequisites

- 014 (moves the tests)
- 018 (changes the module the test covers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/ollama/test_ollama_connection.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion changes.

## artifact contract

### Files created

- `tests/substrate_language_models/ollama/served_ollama.py`

### Files modified

- `tests/substrate_language_models/ollama/test_ollama_connection.py`

### Edits

**`served_ollama.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in for an Ollama server: it answers each request and keeps it."""

from __future__ import annotations

from collections.abc import Callable

import httpx
import pytest


def serve(
    monkeypatch: pytest.MonkeyPatch, handler: Callable[[httpx.Request], httpx.Response]
) -> list[httpx.Request]:
    seen: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    real = httpx.AsyncClient
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(respond), **kw)
    )
    return seen
```

**`test_ollama_connection.py`**, lines 17–36 at `de6c351f`, as card 014 leaves them. Old:

```python
from substrate_language_models.rate_limit import ProviderQuota, RateLimitedResponder, SemaphorePool

ENDPOINT = "http://ollama.test/api/chat"
OK = {"message": {"content": "hi"}, "done": True}


def _serve(
    monkeypatch: pytest.MonkeyPatch, handler: Callable[[httpx.Request], httpx.Response]
) -> list[httpx.Request]:
    seen: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    real = httpx.AsyncClient
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(respond), **kw)
    )
    return seen
```

New:

```python
from substrate_language_models.rate_limit import ProviderQuota, RateLimitedResponder, SemaphorePool
from tests.substrate_language_models.ollama.served_ollama import serve

ENDPOINT = "http://ollama.test/api/chat"
OK = {"message": {"content": "hi"}, "done": True}
```

Then the calls, from the root of the repository:

```
perl -pi -e 's/\b_serve\(/serve(/g' tests/substrate_language_models/ollama/test_ollama_connection.py
```

### Content assertions

- `sh -c '! grep -nE "(^|[^[:alnum:]_])_serve([^[:alnum:]_]|$)" tests/substrate_language_models/ollama/test_ollama_connection.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_language_models/ollama` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/ollama/served_ollama.py tests/substrate_language_models/ollama/test_ollama_connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/ollama/test_ollama_connection.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: cards 023 and 024 use the same stand-in.
- 21: it replaces the network and none of the project's own pieces.

## done criteria

One stand-in server serves every test of the folder.

## notes

It stands beside the tests that use it, as `tests/record/frames.py` does; only helpers that several folders share are in `tests/support/`. `Callable` is still used in `test_ollama_connection.py`, by the test of a client error.

Build correction, 2026-12-20 (E5): the absence assertion matches the `_serve` identifier, not the `_servers` substring in the preserved test name `test_show_model_posts_to_the_servers_show_route`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
