# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a command-line responder error names the missing working folder or program."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.model_call import ModelRequest
from substrate.utils import describe_error


async def test_cli_names_a_missing_working_folder(tmp_path: Path) -> None:
    gone = tmp_path / "workspace-that-was-deleted"
    responder = CommandLineResponder(
        [sys.executable, "-c", "print('hi')"], name="claude:opus-4-5", cwd=gone
    )
    with pytest.raises(FileNotFoundError) as caught:
        await responder.respond(ModelRequest(prompt="hello"))
    text = describe_error(caught.value)
    assert "claude:opus-4-5" in text and str(gone) in text and "working folder" in text, text


async def test_cli_names_a_missing_program(tmp_path: Path) -> None:
    responder = CommandLineResponder(["no-such-cli-297"], name="ghost", cwd=tmp_path)
    with pytest.raises(FileNotFoundError) as caught:
        await responder.respond(ModelRequest(prompt="hello"))
    text = describe_error(caught.value)
    assert "ghost" in text and "no-such-cli-297" in text and "PATH" in text, text
