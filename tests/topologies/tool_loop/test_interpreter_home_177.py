# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""

from __future__ import annotations

from pathlib import Path

from substrate.cli.interpreter import OWN_PYTHONHOME, own_interpreter_env
from substrate.agents.tools.shell_tool import Bash
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS
from tests.support.python_home import BUNDLE

SHOW = 'printf "%s" "${PYTHONHOME-unset}"'


def test_the_release_moves_the_home_aside(released: None) -> None:
    import os

    assert "PYTHONHOME" not in os.environ and os.environ[OWN_PYTHONHOME] == BUNDLE
    assert own_interpreter_env()["PYTHONHOME"] == BUNDLE
    assert own_interpreter_env({"PYTHONHOME": "/x", OWN_PYTHONHOME: BUNDLE})["PYTHONHOME"] == "/x"


def test_a_sessions_bash_gets_no_home(released: None, tmp_path: Path) -> None:
    out = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )["bash"].run(Bash(SHOW))
    assert "unset" in str(out) and BUNDLE not in str(out)
