# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""

from __future__ import annotations


from substrate.cli.interpreter import OWN_PYTHONHOME, own_interpreter_env
from tests.support.python_home import BUNDLE


def test_the_release_moves_the_home_aside(released: None) -> None:
    import os

    assert "PYTHONHOME" not in os.environ and os.environ[OWN_PYTHONHOME] == BUNDLE
    assert own_interpreter_env()["PYTHONHOME"] == BUNDLE
    assert own_interpreter_env({"PYTHONHOME": "/x", OWN_PYTHONHOME: BUNDLE})["PYTHONHOME"] == "/x"
