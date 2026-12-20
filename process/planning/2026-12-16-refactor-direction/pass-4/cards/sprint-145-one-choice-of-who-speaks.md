---
id: 145
status: pending
phase: 4
pass_kind: functional
---

# Sprint 145 — one function chooses who speaks in a conversation

## scope

`examples/conversation/responders.py` is created. Its one function, `speaker_responders`, gives the two sides of a conversation their Responders: the example's stand-ins when no model is named, or one model for both. `tests/examples/conversation/test_responders.py` tests it. The card is built after 109 and before 120.

## prerequisites

- 010 (creates `examples/responders.py`)
- 109 (finishes the package the module stands in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/conversation/engine.py`, `speakers`
- `examples/responders.py`, as card 010 creates it
- `tests/examples/test_responders.py`, as card 011 creates it

## signal contract

### Emits

- none; the module runs nothing

### Consumes

- the files under `context_files`

### Invariants

- No model is called, and none is named, unless `--model` was given.

## artifact contract

### Files created

- `examples/conversation/responders.py`
- `tests/examples/conversation/test_responders.py`

### Files modified

- none

### Edits

**`examples/conversation/responders.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responders of a conversation's two sides: the example's stand-ins, or one model for both."""

from __future__ import annotations

from examples.responders import model_responder
from substrate.models.model_call import Responder

TURN_MAX_TOKENS = 1024


def speaker_responders(
    model: str | None, stand_ins: tuple[Responder, Responder]
) -> tuple[Responder, Responder]:
    if model is None:
        return stand_ins
    responder = model_responder(model, max_tokens=TURN_MAX_TOKENS)
    return responder, responder
```

**`tests/examples/conversation/test_responders.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the stand-ins speak when no model is named, and that a named model speaks for both."""

from examples.conversation.responders import speaker_responders
from substrate.models.deterministic_responder import DeterministicResponder

_STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))


def test_the_stand_ins_speak_when_no_model_is_named():
    assert speaker_responders(None, _STAND_INS) == _STAND_INS


def test_a_named_model_speaks_for_both_sides_within_the_length_of_a_turn():
    for responder in speaker_responders("llama3.2:1b", _STAND_INS):
        _, request = responder.chat_request("Open the conversation.")

        assert request["model"] == "llama3.2:1b"
        assert request["options"]["num_predict"] == 1024
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.responders import speaker_responders"`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/conversation/test_responders.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/responders.py tests/examples/conversation/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/responders.py tests/examples/conversation/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_responders.py` returns 0

## observation contract

### Input fixtures

- No name, and the name `llama3.2:1b`.

### Expected output

- The stand-ins themselves; or two Responders whose request names the model and caps the answer at 1,024 tokens. No network is called.

## rules

- 7: the cap is in the module it configures.
- 12: `model_responder` makes the adapter. The choice is made here once for the four examples, because it changes for all of them together.
- 18: the choice of a model is at the edge, as the form says; no `topology.py` imports this module.

## done criteria

Each of the four command lines asks this function who speaks.

## notes

One Responder serves both sides, because each turn brings its own system prompt and a Responder keeps nothing of a call.

The module is reached by its path and is not on the package's face. Every `topology.py` of the group imports the face, and would load the model adapter with it.

The number is out of order because the card was written after the review; 116 to 119 do not need it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
