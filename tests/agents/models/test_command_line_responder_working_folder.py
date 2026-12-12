# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 114: a CLI driver runs in the directory it is given, the session's workspace.

The command prints its working directory; the prompt rides as one more argv entry, which the
printing script ignores. Before the sprint, `CommandLineResponder` set no `cwd`, so the CLI ran in
the server's directory (the app bundle or the kernel repo) whatever the session's workspace.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from substrate.agents.model_call import ModelRequest
from substrate.agents.command_line.responder import CommandLineResponder

_PWD = [sys.executable, "-c", "import os; print(os.getcwd())"]


async def test_respond_to_runs_in_cwd(tmp_path: Path) -> None:
    reply = await CommandLineResponder(_PWD, cwd=tmp_path).respond(ModelRequest(prompt="hi"))
    assert Path(reply.text) == tmp_path.resolve()


async def test_without_cwd_it_runs_where_the_caller_runs() -> None:
    here = Path(os.getcwd()).resolve()
    reply = await CommandLineResponder(_PWD).respond(ModelRequest(prompt="hi"))
    assert Path(reply.text) == here
