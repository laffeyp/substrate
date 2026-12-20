---
id: 022
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 022 — the context length is read from a server's reply

## scope

`tests/substrate_language_models/ollama/test_ollama_context_tokens.py` replaces `httpx.post`, as the test of the connection does, and no longer puts a made-up module in the place of `httpx`.

## prerequisites

- 014 (moves the test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/ollama/test_ollama_context_tokens.py`
- `src/substrate_language_models/ollama/introspection.py`
- `src/substrate_language_models/ollama/connection.py`, `show_model`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The three model families, the request, its time limits and the two errors are still tested.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/ollama/test_ollama_context_tokens.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a model's context length is read from Ollama, and that its absence is an error."""

import httpx
import pytest

from substrate_language_models.exceptions import ContextLengthUnknownError
from substrate_language_models.ollama.responder import OllamaResponder


def _show(monkeypatch, shown):
    asked = []

    def post(url, json, timeout):
        asked.append((url, json, timeout))
        return httpx.Response(200, json=shown, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    return asked


@pytest.mark.parametrize(
    ("key", "length"),
    [
        ("llama.context_length", 131_072),
        ("qwen2.context_length", 32_768),
        ("deepseek4.context_length", 1_048_576),
    ],
)
def test_the_context_length_is_read_for_each_model_family(monkeypatch, key, length):
    _show(monkeypatch, {"model_info": {"general.parameter_count": 1_000_000, key: length}})

    assert OllamaResponder("m").context_tokens() == length


def test_the_server_is_asked_about_the_model_by_name(monkeypatch):
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    asked = _show(monkeypatch, {"model_info": {"llama.context_length": 131_072}})

    OllamaResponder("llama3.2:1b").context_tokens()

    assert asked == [
        (
            "http://localhost:11434/api/show",
            {"name": "llama3.2:1b"},
            httpx.Timeout(30.0, connect=10.0),
        )
    ]


@pytest.mark.parametrize("shown", [{"model_info": {"general.parameter_count": 1_000_000}}, {}])
def test_a_model_that_reports_no_context_length_is_an_error(monkeypatch, shown):
    _show(monkeypatch, shown)

    with pytest.raises(ContextLengthUnknownError, match="mystery:1b"):
        OllamaResponder("mystery:1b").context_tokens()
```

### Content assertions

- `sh -c '! grep -n "SimpleNamespace\|__import__" tests/substrate_language_models/ollama/test_ollama_context_tokens.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/ollama/test_ollama_context_tokens.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/ollama/test_ollama_context_tokens.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/ollama/test_ollama_context_tokens.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: the three tests of one behavior are one, with three cases.
- 21: only the network is replaced. The reply is a real `httpx.Response`.

## done criteria

Six cases pass, for the five tests there were.

## notes

No behavior loses its test: each family, the request and each missing field has its case.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
