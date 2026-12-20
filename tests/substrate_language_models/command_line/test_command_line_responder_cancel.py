# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that cancelling a command-line model call stops the command and its children."""

from __future__ import annotations

import asyncio
from pathlib import Path

from substrate_language_models.model_call import ModelRequest
from substrate_language_models.command_line.responder import CommandLineResponder


def _alive(pid: int) -> bool:
    import subprocess

    state = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True
    ).stdout.strip()
    return bool(state) and not state.startswith("Z")


def test_cancel_kills_the_cli_and_its_children(tmp_path: Path) -> None:
    pids = tmp_path / "pids"
    cmd = ["sh", "-c", f"sleep 30 & echo $! > {pids}; echo $$ >> {pids}; wait"]
    r = CommandLineResponder(cmd, name="fake")

    async def go() -> None:
        task = asyncio.create_task(r.respond(ModelRequest(prompt="hello")))
        for _ in range(100):
            await asyncio.sleep(0.05)
            if pids.exists() and len(pids.read_text().split()) == 2:
                break
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(go())
    child, shell = (int(x) for x in pids.read_text().split())
    for _ in range(40):
        if not _alive(child) and not _alive(shell):
            break
        asyncio.run(asyncio.sleep(0.05))
    assert not _alive(shell), "the CLI process survived the cancel"
    assert not _alive(child), "a process the CLI started survived the cancel"
