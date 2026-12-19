---
id: 011
status: pending
phase: 4
pass_kind: observation
---

# Sprint 011 — the Responder of a named model is tested

## scope

`tests/examples/test_responders.py` is created. It checks the request that the Responder of a named model builds, with the example's settings and without any.

## prerequisites

- 010 (creates `examples/responders.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/responders.py`, as card 010 creates it
- `src/substrate/models/ollama/responder.py`, `chat_request`
- `tests/models/test_system_channel_requests.py`, which reads a request the same way

## signal contract

### Emits

- none; no Topology runs and no model is called

### Consumes

- the files under `context_files`

### Invariants

- The test calls no network.

## artifact contract

### Files created

- `tests/examples/test_responders.py`

### Files modified

- none

### Edits

**`tests/examples/test_responders.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the model an example names is asked with the settings the example gives."""

from examples.responders import model_responder


def test_the_named_model_is_asked_with_the_examples_settings():
    responder = model_responder(
        "llama3.2:1b", system="Answer in one word.", temperature=0.9, max_tokens=64, seed=4
    )

    _, request = responder.chat_request("Capital of France?")

    assert request["model"] == "llama3.2:1b"
    assert request["messages"] == [
        {"role": "system", "content": "Answer in one word."},
        {"role": "user", "content": "Capital of France?"},
    ]
    settings = request["options"]
    assert (settings["temperature"], settings["num_predict"], settings["seed"]) == (0.9, 64, 4)


def test_a_model_named_alone_is_asked_without_a_system_prompt_or_a_seed():
    _, request = model_responder("llama3.2:1b").chat_request("Capital of France?")

    assert request["messages"] == [{"role": "user", "content": "Capital of France?"}]
    assert request["options"]["temperature"] == 0.0
    assert "seed" not in request["options"]
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/test_responders.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_responders.py` returns 0

## observation contract

### Input fixtures

- The name `llama3.2:1b`, with and without settings.

### Expected output

- The request's `model`, `messages` and `options` as the tests state them.

## rules

- 10: the test of a module at the top of `examples/` is at the top of `tests/examples/`.
- 21: the request is read through `chat_request`, the adapter's public method, and the model itself, the outside world, is not called.

## done criteria

The two tests pass.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
