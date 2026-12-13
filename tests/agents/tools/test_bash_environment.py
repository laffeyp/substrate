# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bash tool leaves the names it is given out of the shell it starts, and keeps the rest."""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.agents.tools.shell_tool import Bash
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from tests.support.shell_exclusions import SHELL_EXCLUSIONS
from tests.support.python_home import BUNDLE

SHOW = 'printf "%s" "${PYTHONHOME-unset}"'


@pytest.fixture
def exclusions_set(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for var in sorted(SHELL_EXCLUSIONS):
        monkeypatch.setenv(var, str(tmp_path / f"value-of-{var}"))


def _assert_var_not_set(stdout: str, var: str) -> None:
    lines = stdout.splitlines()
    assert not any(line.startswith(f"{var}=") for line in lines), (
        f"{var} leaked into the shell environment"
    )


def test_bash_leaves_excluded_names_out(exclusions_set: None, tmp_path: Path) -> None:
    out = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SHELL_EXCLUSIONS,
    )["bash"].run(Bash("env | sort"))
    stdout = str(out.get("stdout", ""))
    for var in SHELL_EXCLUSIONS:
        _assert_var_not_set(stdout, var)


def test_bash_keeps_other_variables(exclusions_set: None, tmp_path: Path) -> None:
    import os

    os.environ["KEEP_ME"] = "still-here"
    try:
        out = file_and_shell_suite(
            tmp_path,
            owner="test",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SHELL_EXCLUSIONS,
        )["bash"].run(Bash("env | sort"))
        stdout = str(out.get("stdout", ""))
        assert "KEEP_ME=still-here" in stdout
        for var in SHELL_EXCLUSIONS:
            _assert_var_not_set(stdout, var)
    finally:
        os.environ.pop("KEEP_ME", None)


def test_a_sessions_bash_gets_no_home(released: None, tmp_path: Path) -> None:
    out = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SHELL_EXCLUSIONS,
    )["bash"].run(Bash(SHOW))
    assert "unset" in str(out) and BUNDLE not in str(out)
