# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 513: the bash tool strips Substrate's launch variables from the shell it starts.

A session's shell must not inherit `SUBSTRATE_PYTHONHOME`, `SUBSTRATE_HOME`,
`SUBSTRATE_TRACE_DIR`, `SUBSTRATE_BOOT_ID`, or `SUBSTRATE_PARENT_PID`. In particular,
`SUBSTRATE_PYTHONHOME` leaks to `uv run python` as `PYTHONHOME` and makes it import
the encodings module from the wrong home."""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.agents.tools.shell_tool import Bash
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS
from tests.support.python_home import BUNDLE

SHOW = 'printf "%s" "${PYTHONHOME-unset}"'

LAUNCH_VARS = (
    "SUBSTRATE_PYTHONHOME",
    "SUBSTRATE_HOME",
    "SUBSTRATE_TRACE_DIR",
    "SUBSTRATE_BOOT_ID",
    "SUBSTRATE_PARENT_PID",
)

SHOW = 'printf "%s" "${%s-unset}"'


@pytest.fixture
def launch_vars_set(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Absolute values under tmp_path. A relative value made the bash tool resolve
    # its state dir into the repo cwd — the 2026-11-29 full-suite run left a
    # `value-of-SUBSTRATE_HOME/` debris directory behind.
    for var in LAUNCH_VARS:
        monkeypatch.setenv(var, str(tmp_path / f"value-of-{var}"))


def _assert_var_not_set(stdout: str, var: str) -> None:
    # `env | sort` prints one NAME=value per line, so the variable is set iff a line
    # starts with "NAME=". A bare substring check is wrong: another variable's VALUE
    # may contain the substring — running this suite from inside a Substrate session
    # carries npm_lifecycle_script="... SUBSTRATE_HOME=$HOME/.substrate-dev electron .",
    # which is not a leak of SUBSTRATE_HOME itself (2026-11-29, sprint 549's full-suite run).
    lines = stdout.splitlines()
    assert not any(line.startswith(f"{var}=") for line in lines), (
        f"{var} leaked into the shell environment"
    )


def test_bash_strips_substrate_launch_vars(launch_vars_set: None, tmp_path: Path) -> None:
    out = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )["bash"].run(Bash("env | sort"))
    stdout = str(out.get("stdout", ""))
    for var in LAUNCH_VARS:
        _assert_var_not_set(stdout, var)


def test_bash_keeps_other_variables(launch_vars_set: None, tmp_path: Path) -> None:
    import os

    os.environ["KEEP_ME"] = "still-here"
    try:
        out = file_and_shell_suite(
            tmp_path,
            owner="test",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        )["bash"].run(Bash("env | sort"))
        stdout = str(out.get("stdout", ""))
        assert "KEEP_ME=still-here" in stdout
        for var in LAUNCH_VARS:
            _assert_var_not_set(stdout, var)
    finally:
        os.environ.pop("KEEP_ME", None)


def test_a_sessions_bash_gets_no_home(released: None, tmp_path: Path) -> None:
    out = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )["bash"].run(Bash(SHOW))
    assert "unset" in str(out) and BUNDLE not in str(out)
