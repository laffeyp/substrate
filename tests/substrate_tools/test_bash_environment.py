# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that bash leaves the names it is given out of the shell it starts, and keeps the rest."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import Bash, bash
from tests.support.python_home import BUNDLE
from tests.support.shell_exclusions import SHELL_EXCLUSIONS


def _answer(root: Path, command: str) -> dict[str, Any]:
    return bash(
        root,
        "test",
        TaskTable(root / "bash"),
        Bash(command),
        environment_exclusions=SHELL_EXCLUSIONS,
    )


@pytest.fixture
def names_in_the_shell(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, str]:
    for name in SHELL_EXCLUSIONS:
        monkeypatch.setenv(name, "left out")
    monkeypatch.setenv("KEEP_ME", "still-here")
    output = str(_answer(tmp_path, "env")["stdout"])
    return dict(line.split("=", 1) for line in output.splitlines() if "=" in line)


def test_the_names_given_are_left_out_of_the_shell(names_in_the_shell: dict[str, str]) -> None:
    assert names_in_the_shell.keys().isdisjoint(SHELL_EXCLUSIONS)


def test_every_other_name_stays_in_the_shell(names_in_the_shell: dict[str, str]) -> None:
    assert names_in_the_shell["KEEP_ME"] == "still-here"


def test_a_shell_gets_no_python_home_once_the_program_released_its_own(
    released: None, tmp_path: Path
) -> None:
    answer = _answer(tmp_path, 'printf "%s" "${PYTHONHOME-unset}"')
    assert "unset" in str(answer) and BUNDLE not in str(answer)
