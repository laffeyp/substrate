# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a command-line responder runs in the folder it is given."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from substrate_language_models.model_call import ModelRequest
from substrate_language_models.command_line.responder import CommandLineResponder

_PWD = [sys.executable, "-c", "import os; print(os.getcwd())"]


async def test_respond_to_runs_in_cwd(tmp_path: Path) -> None:
    reply = await CommandLineResponder(_PWD, cwd=tmp_path).respond(ModelRequest(prompt="hi"))
    assert Path(reply.text) == tmp_path.resolve()


async def test_without_cwd_it_runs_where_the_caller_runs() -> None:
    here = Path(os.getcwd()).resolve()
    reply = await CommandLineResponder(_PWD).respond(ModelRequest(prompt="hi"))
    assert Path(reply.text) == here
