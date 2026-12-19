---
id: 221
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 221 — a stand-in model echoes its prompt

## scope

`tests/support/echoing_model.py` is created with `Echoes`, a Responder whose answer is the prompt it was given. The tests of the pipeline, of best-of-N verified and of the research sweep use it.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- `tests/support/model_call_stubs.py` does not change.

## artifact contract

### Files created

- `tests/support/echoing_model.py`

### Files modified

- none

### Edits

**`tests/support/echoing_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in Responder that answers with its prompt, so a record shows what a model was asked."""

from __future__ import annotations

from substrate.models.model_call import ModelRequest, ModelResponse

from .model_call_stubs import USAGE


class Echoes:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text=request.prompt, usage=USAGE)
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from tests.support.echoing_model import Echoes; from substrate.models.model_call import Responder; assert isinstance(Echoes(), Responder)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/echoing_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/echoing_model.py` returns 0

## observation contract

None; the tests of cards 231, 245 and 257 use it.

## rules

- 7: a helper that several test folders share is in `tests/support/`, in a module named for what it holds.
- 12: `USAGE` is the one the other stand-ins give.
- 21: with `Echoes`, a test reads from the record what a model was asked, and needs no look inside a Topology.

## done criteria

The helper imports, and it is a Responder.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
