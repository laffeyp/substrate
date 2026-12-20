# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the command-line and Ollama responders pass the system prompt of a call."""

from __future__ import annotations

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.ollama.responder import OllamaResponder


def test_cli_call_with_and_without_a_flag() -> None:
    flagged = CommandLineResponder(["claude", "-p"], system_flag=["--system-prompt"])
    assert flagged.system_channel
    assert flagged._call("P", "S") == (["claude", "-p", "--system-prompt", "S"], "P")
    assert flagged._call("P", "") == (["claude", "-p", "--system-prompt", ""], "P")
    assert flagged.at("/tmp")._call("P", "S") == (["claude", "-p", "--system-prompt", "S"], "P")
    bare = CommandLineResponder(["codex", "exec"])
    assert not bare.system_channel
    assert bare._call("P", "S") == (["codex", "exec"], "S\n\nP")


def test_ollama_sends_the_call_system_as_a_system_message() -> None:
    r = OllamaResponder("m", system="FALLBACK")
    _h, payload = r.chat_request("P", system="S")
    assert payload["messages"] == [
        {"role": "system", "content": "S"},
        {"role": "user", "content": "P"},
    ]
    _h, payload = r.chat_request("P")
    assert payload["messages"][0] == {"role": "system", "content": "FALLBACK"}
