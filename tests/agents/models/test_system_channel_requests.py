# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K272: the system channel (session vocabulary § P.3).

A bundle's style goes on the driver's system channel. A driver with one (`system_channel = True`)
receives it as `system=`; any other receives it ahead of the prompt with a blank line between.
Either way `PromptComposed.system` and `.text` are what the driver read.
"""

from __future__ import annotations

from substrate.agents.command_line.responder import CommandLineResponder
from substrate.agents.ollama.responder import OllamaResponder


def test_cli_call_with_and_without_a_flag() -> None:
    # K348: the prompt goes on standard input; the command line holds the system text's flag.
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
    _h, payload = r._request("P", system="S")
    assert payload["messages"] == [
        {"role": "system", "content": "S"},
        {"role": "user", "content": "P"},
    ]
    _h, payload = r._request("P")
    assert payload["messages"][0] == {"role": "system", "content": "FALLBACK"}
