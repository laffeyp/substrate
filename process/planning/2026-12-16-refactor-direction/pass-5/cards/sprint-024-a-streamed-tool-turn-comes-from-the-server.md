---
id: 024
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 024 — a streamed tool turn comes from the server

## scope

`tests/substrate_language_models/ollama/test_ollama_stream_tools.py` serves its streams from the stand-in server, so the Responder under test is whole: no method of it is replaced.

## prerequisites

- 021 (writes `serve`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/ollama/test_ollama_stream_tools.py`
- `tests/substrate_language_models/ollama/served_ollama.py`, as card 021 leaves it
- `src/substrate_language_models/ollama/responder.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The four behaviors are still tested: the pieces in their order, a turn without a tool, the same message as the whole reply, and the error of a cut reply.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/ollama/test_ollama_stream_tools.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the streamed tool turn of OllamaResponder: deltas, tool calls, usage and truncation."""

import json

import httpx
import pytest

from substrate_language_models.model_call import ModelUsage
from substrate_language_models.ollama.responder import OllamaResponder
from tests.substrate_language_models.ollama.served_ollama import serve

_TOOLS = [{"type": "function", "function": {"name": "add"}}]
_TOOL_CALL = {"function": {"name": "add", "arguments": {"a": 2, "b": 3}}}
_END = {
    "done": True,
    "done_reason": "stop",
    "prompt_eval_count": 41,
    "eval_count": 17,
    "prompt_eval_duration": 3_000_000,
    "eval_duration": 5_000_000,
    "total_duration": 90_000_000,
}
_STREAMED = [
    {"message": {"content": "", "thinking": "The user "}, "done": False},
    {"message": {"content": "", "thinking": "wants 2 + 3."}, "done": False},
    {"message": {"content": "Adding ", "thinking": ""}, "done": False},
    {"message": {"content": "now."}, "done": False},
    {"message": {"content": "", "tool_calls": [_TOOL_CALL]}, **_END},
]
_WHOLE = {"message": {"content": "Adding now.", "tool_calls": [_TOOL_CALL]}, **_END}


def _stream(chunks):
    return httpx.Response(200, text="\n\n".join(json.dumps(chunk) for chunk in chunks))


async def _turn(responder):
    return [event async for event in responder.astream_tools("p", _TOOLS, system="s")]


async def test_the_pieces_come_in_order_and_the_last_event_holds_the_whole(monkeypatch):
    serve(monkeypatch, lambda _: _stream(_STREAMED))

    *pieces, done = await _turn(OllamaResponder("m", think=True))

    assert [(piece.kind, piece.text) for piece in pieces] == [
        ("thinking", "The user "),
        ("thinking", "wants 2 + 3."),
        ("content", "Adding "),
        ("content", "now."),
    ]
    assert done.kind == "done"
    assert done.message == {
        "content": "Adding now.",
        "thinking": "The user wants 2 + 3.",
        "tool_calls": [_TOOL_CALL],
    }
    assert done.usage == ModelUsage(model="m", prompt_tokens=41, completion_tokens=17, wall_ms=8)


async def test_the_request_carries_the_prompt_the_system_text_and_the_tools(monkeypatch):
    seen = serve(monkeypatch, lambda _: _stream(_STREAMED))

    await _turn(OllamaResponder("m"))

    (request,) = seen
    sent = json.loads(request.content)
    assert sent["tools"] == _TOOLS
    assert sent["messages"] == [
        {"role": "system", "content": "s"},
        {"role": "user", "content": "p"},
    ]


async def test_a_turn_of_text_alone_has_no_tool_call(monkeypatch):
    chunks = [
        {"message": {"content": "he"}, "done": False},
        {"message": {"content": "llo"}, "done": False},
        {"message": {"content": ""}, "done": True, "eval_count": 2, "prompt_eval_count": 1},
    ]
    serve(monkeypatch, lambda _: _stream(chunks))

    events = await _turn(OllamaResponder("m"))

    assert [event.kind for event in events] == ["content", "content", "done"]
    assert events[-1].message == {"content": "hello", "thinking": "", "tool_calls": []}
    assert events[-1].usage.completion_tokens == 2


async def test_a_streamed_turn_ends_with_the_message_and_usage_of_a_whole_one(monkeypatch):
    def answer(request):
        is_stream = json.loads(request.content)["stream"]
        return _stream(_STREAMED) if is_stream else httpx.Response(200, json=_WHOLE)

    serve(monkeypatch, answer)
    responder = OllamaResponder("m")

    message, usage = await responder.achat_tools_metered("p", _TOOLS, system="s")
    done = (await _turn(responder))[-1]

    assert done.message["content"] == message["content"]
    assert done.message["tool_calls"] == message["tool_calls"]
    assert done.usage == usage


async def test_a_turn_cut_at_the_cap_is_an_error(monkeypatch):
    chunks = [
        {"message": {"content": "half "}, "done": False},
        {"message": {"content": "an ans"}, "done": True, "done_reason": "length"},
    ]
    serve(monkeypatch, lambda _: _stream(chunks))

    with pytest.raises(RuntimeError, match="truncated"):
        await _turn(OllamaResponder("m"))
```

### Content assertions

- `sh -c '! grep -nE "_async_chat|astream_chat|type: ignore" tests/substrate_language_models/ollama/test_ollama_stream_tools.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/ollama/test_ollama_stream_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/ollama/test_ollama_stream_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/ollama/test_ollama_stream_tools.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `serve` stands in for the server.
- 21: only the outside world is replaced.

## done criteria

The test reads what the adapter makes of the bytes a server sends.

## notes

The chunks are joined by an empty line, which the first version of the test also had between two of them: the adapter skips it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
