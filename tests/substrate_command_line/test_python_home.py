# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""

from __future__ import annotations


from substrate_command_line.interpreter import OWN_PYTHONHOME, own_interpreter_env
from tests.support.python_home import BUNDLE


def test_the_release_moves_the_home_aside(released: None) -> None:
    import os

    assert "PYTHONHOME" not in os.environ and os.environ[OWN_PYTHONHOME] == BUNDLE
    assert own_interpreter_env()["PYTHONHOME"] == BUNDLE
    assert own_interpreter_env({"PYTHONHOME": "/x", OWN_PYTHONHOME: BUNDLE})["PYTHONHOME"] == "/x"
