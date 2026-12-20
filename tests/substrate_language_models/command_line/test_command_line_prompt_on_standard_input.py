# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a command-line responder sends its prompt on standard input, however long."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from substrate_language_models.model_call import ModelRequest
from substrate_language_models.command_line.stream_parsers import StreamReply
from substrate_language_models.command_line.responder import CommandLineResponder

FAKE = """
import json, sys
data = sys.stdin.read()
print(json.dumps({"args": sys.argv[1:], "stdin_bytes": len(data.encode()), "head": data[:40], "tail": data[-20:]}))
"""
FAKE_STREAM = """
import json, sys
data = sys.stdin.read()
reply = json.dumps({"args": sys.argv[1:], "stdin_bytes": len(data.encode()), "tail": data[-20:]})
print(json.dumps({"type": "result", "result": reply}))
"""
BIG = "x" * 2_000_000 + " the end"


def _cli(tmp_path: Path, body: str, **kw: object) -> CommandLineResponder:
    script = tmp_path / "fake_cli.py"
    script.write_text(body, encoding="utf-8")
    return CommandLineResponder([sys.executable, str(script)], **kw)  # type: ignore[arg-type]


async def test_respond_to_routes_the_system_text_over_its_flag(tmp_path: Path) -> None:
    reply = await _cli(tmp_path, FAKE, system_flag=["--system-prompt"]).respond(
        ModelRequest(prompt=BIG, system="S")
    )
    seen = json.loads(reply.text)
    assert seen["args"] == ["--system-prompt", "S"]
    assert seen["stdin_bytes"] == len(BIG.encode()) and seen["tail"].endswith("the end")


async def test_respond_to_folds_the_system_text_without_a_flag(tmp_path: Path) -> None:
    reply = await _cli(tmp_path, FAKE).respond(ModelRequest(prompt=BIG, system="S"))
    seen = json.loads(reply.text)
    assert seen["args"] == []
    assert seen["head"].startswith("S\n\nxxx") and seen["tail"].endswith("the end")


def test_astream_sends_the_prompt_on_stdin(tmp_path: Path) -> None:
    cli = _cli(
        tmp_path, FAKE_STREAM, system_flag=["--system-prompt"], stream_format="claude-stream-json"
    )

    async def run() -> list[object]:
        return [item async for item in cli.astream(BIG, system="S")]

    (reply,) = [i for i in asyncio.run(run()) if isinstance(i, StreamReply)]
    seen = json.loads(reply.text)
    assert seen["args"] == ["--system-prompt", "S"]
    assert seen["stdin_bytes"] == len(BIG.encode()) and seen["tail"].endswith("the end")


async def test_a_short_prompt_takes_the_same_path(tmp_path: Path) -> None:
    reply = await _cli(tmp_path, FAKE, system_flag=["--system-prompt"]).respond(
        ModelRequest(prompt="hi", system="")
    )
    seen = json.loads(reply.text)
    assert seen["args"] == ["--system-prompt", ""] and seen["stdin_bytes"] == 2
