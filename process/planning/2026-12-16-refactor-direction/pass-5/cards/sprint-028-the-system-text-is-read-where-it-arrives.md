---
id: 028
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 028 — the system text is read where it arrives

## scope

`tests/substrate_language_models/test_system_channel_requests.py` runs a program that prints what it was given, and asserts on that in place of the private `_call`.

## prerequisites

- 014 (moves the test)
- 016 (changes the Responder it tests)
- 019, 021, 022, 023, 024, 025, 026, 027 (the last command reads the files they finish)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/test_system_channel_requests.py`
- `src/substrate_language_models/command_line/responder.py`, as card 016 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Each case of the old test is asserted: a flag with a system text, a flag with none, a Responder moved by `at`, and no flag.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/test_system_channel_requests.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the command-line and Ollama responders pass the system prompt of a call."""

import json
import sys

import pytest

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.model_call import ModelRequest
from substrate_language_models.ollama.responder import OllamaResponder

_ECHO = [
    sys.executable,
    "-c",
    "import json, sys; print(json.dumps([sys.argv[1:], sys.stdin.read()]))",
]


async def _received(responder, system):
    reply = await responder.respond(ModelRequest(prompt="P", system=system))
    arguments, stdin = json.loads(reply.text)
    return arguments, stdin


@pytest.mark.parametrize("system", ["S", ""])
async def test_a_program_with_a_flag_gets_the_system_text_after_it(system, tmp_path):
    flagged = CommandLineResponder(_ECHO, system_flag=["--system-prompt"])

    assert flagged.system_channel
    for responder in (flagged, flagged.at(tmp_path)):
        assert await _received(responder, system) == (["--system-prompt", system], "P")


async def test_a_program_without_a_flag_gets_the_system_text_before_the_prompt():
    bare = CommandLineResponder(_ECHO)

    assert not bare.system_channel
    assert await _received(bare, "S") == ([], "S\n\nP")


@pytest.mark.parametrize(("system", "sent"), [("S", "S"), ("", "FALLBACK")])
def test_ollama_gets_the_system_text_of_the_call_or_its_own(system, sent):
    _, payload = OllamaResponder("m", system="FALLBACK").chat_request("P", system=system)

    assert payload["messages"] == [
        {"role": "system", "content": sent},
        {"role": "user", "content": "P"},
    ]
```

### Content assertions

- `sh -c '! grep -n "_call(" tests/substrate_language_models/test_system_channel_requests.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/substrate_language_models` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: the program is the outside world; what reaches it is the behavior.

## done criteria

Every file under `tests/substrate_language_models/` passes every code a test can be held to.

## notes

The last command reads the whole folder, because this card finishes it, and it runs after cards 019 and 021 to 027. `INP001` does not apply to tests, and `BLE001` is left out because `test_ollama_context_truncation_real_model.py` has one marked line with its reason.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
