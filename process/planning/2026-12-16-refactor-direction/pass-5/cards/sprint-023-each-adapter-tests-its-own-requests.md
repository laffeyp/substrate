---
id: 023
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 023 — each adapter tests its own requests

## scope

The test of the Ollama server's address moves from the tests of the command line to `ollama/test_ollama_request.py`. Both files test one behavior at a time and reach into no private member.

## prerequisites

- 016 (changes the command-line Responder)
- 021 (writes `serve`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/command_line/test_command_line_and_ollama_responders.py`
- `tests/substrate_language_models/ollama/test_ollama_request.py`
- `tests/substrate_language_models/ollama/served_ollama.py`, as card 021 leaves it
- `src/substrate_language_models/ollama/responder.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Each assertion of the two files has its place in the new text.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/command_line/test_command_line_responder_reply.py`, the new name of `test_command_line_and_ollama_responders.py`
- `tests/substrate_language_models/ollama/test_ollama_request.py`

### Edits

1. The name, from the root of the repository:

```
git mv tests/substrate_language_models/command_line/test_command_line_and_ollama_responders.py tests/substrate_language_models/command_line/test_command_line_responder_reply.py
```

2. **`test_command_line_responder_reply.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the reply of a command-line model, and the errors of one that gives none."""

import sys

import pytest

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.model_call import ModelRequest


async def test_the_reply_is_what_the_program_prints():
    echo = CommandLineResponder(
        [sys.executable, "-c", "import sys; print('cli:' + sys.stdin.read())"]
    )

    reply = await echo.respond(ModelRequest(prompt="hello"))

    assert reply.text == "cli:hello"


@pytest.mark.parametrize(
    ("program", "complaint"), [("import sys; sys.exit(3)", "exit 3"), ("pass", "no output")]
)
async def test_a_program_that_fails_or_says_nothing_is_an_error(program, complaint):
    responder = CommandLineResponder([sys.executable, "-c", program], name="mute")

    with pytest.raises(RuntimeError, match=f"mute.*{complaint}"):
        await responder.respond(ModelRequest(prompt="x"))
```

3. **`test_ollama_request.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests where an Ollama request goes, when it carries a token cap, and what a cut reply does."""

import httpx
import pytest

from substrate_language_models.model_call import ModelRequest
from substrate_language_models.ollama.responder import OllamaResponder
from tests.substrate_language_models.ollama.served_ollama import serve


def _options(responder):
    _, payload = responder.chat_request("hi")
    return payload["options"]


@pytest.mark.parametrize(
    ("configured", "given", "address"),
    [
        (None, None, "http://localhost:11434/api/chat"),
        ("http://host.docker.internal:11434", None, "http://host.docker.internal:11434/api/chat"),
        ("http://host.docker.internal:11434", "http://other:1234", "http://other:1234/api/chat"),
    ],
)
async def test_a_request_goes_to_the_server_that_is_named(monkeypatch, configured, given, address):
    if configured is None:
        monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    else:
        monkeypatch.setenv("OLLAMA_BASE_URL", configured)
    seen = serve(monkeypatch, lambda _: httpx.Response(200, json={"message": {"content": "hi"}}))

    await OllamaResponder("m", base_url=given).respond(ModelRequest(prompt="p"))

    assert [str(request.url) for request in seen] == [address]


@pytest.mark.parametrize("model", ["m", "cloud"])
def test_a_local_model_is_capped_at_its_context_window(model):
    options = _options(OllamaResponder(model))

    assert options["num_predict"] == options["num_ctx"]


@pytest.mark.parametrize("model", ["glm-5.2:cloud", "qwen3-coder:480b-cloud"])
def test_a_cloud_model_gets_no_cap_unless_one_is_given(model):
    assert "num_predict" not in _options(OllamaResponder(model, num_ctx=262_144))


@pytest.mark.parametrize("model", ["m", "glm-5.2:cloud"])
def test_a_cap_that_is_given_is_sent(model):
    assert _options(OllamaResponder(model, max_tokens=64))["num_predict"] == 64


def test_a_reply_cut_at_the_cap_is_an_error():
    with pytest.raises(RuntimeError, match="token cap"):
        OllamaResponder("m").streamed_reply("partial", {"done_reason": "length"})


def test_the_space_around_a_reply_is_taken_off():
    reply = OllamaResponder("m").streamed_reply(" ok ", {"done_reason": "stop"})

    assert reply.text == "ok"
```

### Content assertions

- `test ! -e tests/substrate_language_models/command_line/test_command_line_and_ollama_responders.py`
- `sh -c '! grep -nE "\._[a-z]" tests/substrate_language_models/ollama/test_ollama_request.py tests/substrate_language_models/command_line/test_command_line_responder_reply.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/command_line/test_command_line_responder_reply.py tests/substrate_language_models/ollama/test_ollama_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/command_line/test_command_line_responder_reply.py tests/substrate_language_models/ollama/test_ollama_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/command_line/test_command_line_responder_reply.py tests/substrate_language_models/ollama/test_ollama_request.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a test stands in the folder of the module it tests.
- 21: one behavior each, through the public interface. The address is read from the request that was sent.

## done criteria

No test of the command line names Ollama.

## notes

`streamed_reply` is public, and it reads the reply with the same method as a whole one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
