# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest


async def test_cli_responder_shells_any_command_line_model_and_fails_loud() -> None:
    # CommandLineResponder turns ANY command-line model into a Responder: it runs the command
    # with the prompt
    # on its standard input (K348; before, the final argument) and returns stdout. A stub command
    # (no real CLI needed) proves the mechanism; `claude -p` / `gemini -p` are the SAME shape,
    # exercised live. Substrate's tool loop provides the tools, so even a plain prompt->text CLI
    # drives the real tool suite.
    from substrate.agents.command_line.responder import CommandLineResponder
    from substrate.agents.model_call import ModelRequest

    echo = CommandLineResponder(["python3", "-c", "import sys; print('cli:' + sys.stdin.read())"])
    assert (await echo.respond(ModelRequest(prompt="hello"))).text == "cli:hello"

    # a non-zero exit is a LOUD failure, never a silent stub (the loop turns it into a typed
    # ToolResult(ok=False); the Responder itself raises).
    boom = CommandLineResponder(["python3", "-c", "import sys; sys.exit(3)"], name="boom")
    with pytest.raises(RuntimeError, match="exit 3"):
        await boom.respond(ModelRequest(prompt="x"))

    # empty output also fails loud — a CLI that printed nothing is not a valid reply.
    quiet = CommandLineResponder(["python3", "-c", "pass"], name="quiet")
    with pytest.raises(RuntimeError, match="no output"):
        await quiet.respond(ModelRequest(prompt="x"))


def test_ollama_base_url_env_lets_a_run_reach_ollama_across_a_boundary(monkeypatch) -> None:
    # The container test arena runs the agent INSIDE a container but the model stays on the HOST;
    # OLLAMA_BASE_URL points the Responder at host.docker.internal without touching any call site.
    from substrate.agents.ollama.responder import OllamaResponder

    monkeypatch.setenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
    assert OllamaResponder("m")._endpoint == "http://host.docker.internal:11434/api/chat"

    # an explicit base_url always wins over the env; with neither, the host default holds.
    assert OllamaResponder("m", base_url="http://elsewhere:1234")._endpoint == (
        "http://elsewhere:1234/api/chat"
    )
    monkeypatch.delenv("OLLAMA_BASE_URL")
    assert OllamaResponder("m")._endpoint == "http://localhost:11434/api/chat"
