---
id: 010
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 010 — the name given to `--model` becomes a Responder

## scope

`examples/responders.py` is created. Its one function turns the name of a model into the Responder that asks it, with the system prompt and the settings the example gives. `examples/__init__.py` lists the module.

## prerequisites

- 008 (changes `examples/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/models/model_call.py`
- `src/substrate/models/ollama/responder.py`
- `examples/__init__.py`, as card 008 leaves it

## signal contract

### Emits

- none; the module runs nothing

### Consumes

- the files under `context_files`

### Invariants

- No file of `src/substrate/models/` changes.
- The function does not choose between a model and a stand-in.

## artifact contract

### Files created

- `examples/responders.py`

### Files modified

- `examples/__init__.py`

### Edits

**`examples/responders.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responder for the model an example is told to use with `--model`."""

from __future__ import annotations

from substrate.models.model_call import Responder
from substrate.models.ollama.responder import OllamaResponder


def model_responder(
    model: str,
    *,
    system: str | None = None,
    temperature: float = 0.0,
    max_tokens: int = 0,
    seed: int | None = None,
) -> Responder:
    return OllamaResponder(
        model, system=system, temperature=temperature, max_tokens=max_tokens, seed=seed
    )
```

**`examples/__init__.py`**, the last line, as card 008 leaves it. Old:

```python
__all__ = ["command_line", "prompts"]
```

New:

```python
__all__ = ["command_line", "prompts", "responders"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.responders import model_responder"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/responders.py examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/responders.py examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/responders.py` returns 0

## observation contract

Card 011 observes the module: the request that a named model is asked with.

## rules

- 11: which adapter answers a name is decided here and nowhere else in `examples/`.
- 12: `OllamaResponder`, the adapter every example with a real model uses today.
- 14: no flag switches the function between a model and a stand-in; an example that was given no name does not call it.
- 16: the result is the protocol `Responder`, so no example depends on the adapter.

## done criteria

An example hands the function a name and gets a Responder to hand to its Topology.

## notes

The four settings are the ones the examples and their real-model tests give a model today: `system` and `max_tokens` in the conversation engine and the walkthroughs, `temperature` in the ensemble, the adversarial pair and code evolution, `seed` in `tests/examples/test_real_model_demos.py`. The defaults are those of `OllamaResponder`.

The name goes to the Ollama adapter because that adapter is the one that resolves a bare name. `CommandLineResponder` needs a whole command with its flags, and nothing in substrate maps a name to one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
