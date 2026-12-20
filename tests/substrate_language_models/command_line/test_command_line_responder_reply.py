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
