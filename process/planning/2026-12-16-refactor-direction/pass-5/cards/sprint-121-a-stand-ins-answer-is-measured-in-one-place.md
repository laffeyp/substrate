---
id: 121
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 121 — a stand-in's answer is measured in one place

## scope

The three methods of `src/substrate_testing/responders.py` that test doubles borrow make their `ModelResponse` in one function, and each says by a `Protocol` what the class that borrows it must have. `tests/substrate_testing/test_responders.py` tests the three.

## prerequisites

- 112 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/responders.py`, as card 112 leaves it
- `src/substrate_language_models/model_call.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The three functions keep their names and are borrowed as `respond = plain_respond_to`.
- The usage of an answer is the same: the words sent and received, no time, marked as estimated, and the model named by `_model` or else by the class.

## artifact contract

### Files created

- `tests/substrate_testing/test_responders.py`

### Files modified

- `src/substrate_testing/responders.py`

### Edits

**`responders.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""

from __future__ import annotations

from typing import Protocol

from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    joined_prompt,
)


class _RepliesAtOnce(Protocol):
    def _reply(self, prompt: str, /) -> str: ...


class _RepliesLater(Protocol):
    async def arespond(self, prompt: str, /) -> str: ...


class _HasSystemChannel(Protocol):
    async def arespond(self, prompt: str, /, *, system: str = ...) -> str: ...


def _estimated_response(responder: object, sent: str, text: str) -> ModelResponse:
    usage = ModelUsage(
        model=str(getattr(responder, "_model", type(responder).__name__)),
        prompt_tokens=len(sent.split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return ModelResponse(text=text, usage=usage)


async def plain_respond_to(self: _RepliesAtOnce, request: ModelRequest) -> ModelResponse:
    sent = joined_prompt(request.system, request.prompt)
    return _estimated_response(self, sent, self._reply(sent))


async def arespond_respond_to(self: _RepliesLater, request: ModelRequest) -> ModelResponse:
    sent = joined_prompt(request.system, request.prompt)
    return _estimated_response(self, sent, await self.arespond(sent))


async def channel_respond_to(self: _HasSystemChannel, request: ModelRequest) -> ModelResponse:
    given = {"system": request.system} if request.system else {}
    text = await self.arespond(request.prompt, **given)
    return _estimated_response(self, joined_prompt(request.system, request.prompt), text)
```

**`tests/substrate_testing/test_responders.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the answers of a test double that borrows one of the three respond_to methods."""

from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate_testing.responders import (
    arespond_respond_to,
    channel_respond_to,
    plain_respond_to,
)

_REQUEST = ModelRequest(prompt="how deep", system="be brief")


class Plain:
    respond = plain_respond_to

    def _reply(self, prompt):
        return f"heard {prompt}"


class Later:
    respond = arespond_respond_to
    _model = "stand-in:1b"

    async def arespond(self, prompt):
        return f"heard {prompt}"


class Channel:
    respond = channel_respond_to

    async def arespond(self, prompt, *, system="none"):
        return f"{system}: {prompt}"


async def test_a_plain_double_is_sent_the_system_text_before_the_prompt():
    assert await Plain().respond(_REQUEST) == ModelResponse(
        text="heard be brief\n\nhow deep",
        usage=ModelUsage("Plain", prompt_tokens=4, completion_tokens=5, wall_ms=0, estimated=True),
    )


async def test_a_double_may_answer_later_and_name_its_model():
    response = await Later().respond(_REQUEST)

    assert response.text == "heard be brief\n\nhow deep"
    assert response.usage.model == "stand-in:1b"


async def test_a_double_with_a_system_channel_is_sent_the_two_apart():
    response = await Channel().respond(_REQUEST)

    assert response.text == "be brief: how deep"
    assert response.usage.prompt_tokens == 4


async def test_a_double_with_a_system_channel_is_sent_no_empty_system_text():
    response = await Channel().respond(ModelRequest(prompt="how deep"))

    assert response.text == "none: how deep"
```

### Content assertions

- `sh -c 'test "$(grep -c "ModelUsage($" src/substrate_testing/responders.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/responders.py tests/substrate_testing/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 src/substrate_testing/responders.py tests/substrate_testing/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/responders.py tests/substrate_testing/test_responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/test_responders.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: the usage was written out three times.
- 13: a `Protocol` says what a borrowing class must have.
- 16: no method takes `Any`.

## done criteria

How an answer is measured is written once.

## notes

Only substrate-ui borrows these methods, in 24 of its tests, so this card gives them their first test in substrate.

The double with a system channel is called with one argument when there is no system text, as before, so one that takes no `system` still works.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
