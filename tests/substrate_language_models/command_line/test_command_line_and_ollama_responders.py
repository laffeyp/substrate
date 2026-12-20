# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the reply and failures of a command-line responder, and the Ollama endpoint address."""

import pytest


async def test_cli_responder_shells_any_command_line_model_and_fails_loud() -> None:
    from substrate_language_models.command_line.responder import CommandLineResponder
    from substrate_language_models.model_call import ModelRequest

    echo = CommandLineResponder(["python3", "-c", "import sys; print('cli:' + sys.stdin.read())"])
    assert (await echo.respond(ModelRequest(prompt="hello"))).text == "cli:hello"

    boom = CommandLineResponder(["python3", "-c", "import sys; sys.exit(3)"], name="boom")
    with pytest.raises(RuntimeError, match="exit 3"):
        await boom.respond(ModelRequest(prompt="x"))

    quiet = CommandLineResponder(["python3", "-c", "pass"], name="quiet")
    with pytest.raises(RuntimeError, match="no output"):
        await quiet.respond(ModelRequest(prompt="x"))


def test_ollama_base_url_env_lets_a_run_reach_ollama_across_a_boundary(monkeypatch) -> None:
    from substrate_language_models.ollama.responder import OllamaResponder

    monkeypatch.setenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
    assert OllamaResponder("m")._endpoint == "http://host.docker.internal:11434/api/chat"

    assert OllamaResponder("m", base_url="http://elsewhere:1234")._endpoint == (
        "http://elsewhere:1234/api/chat"
    )
    monkeypatch.delenv("OLLAMA_BASE_URL")
    assert OllamaResponder("m")._endpoint == "http://localhost:11434/api/chat"
