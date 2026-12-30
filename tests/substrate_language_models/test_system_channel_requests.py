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
    _, payload = OllamaResponder("m", num_ctx=4096, system="FALLBACK").chat_request(
        "P", system=system
    )

    assert payload["messages"] == [
        {"role": "system", "content": sent},
        {"role": "user", "content": "P"},
    ]
