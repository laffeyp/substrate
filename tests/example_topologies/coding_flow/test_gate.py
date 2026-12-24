# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the coding flow's gate: the files it takes, what it refuses, and how it ends a command."""

import os
import subprocess
import time

import pytest

from example_topologies.coding_flow.gate import (
    gate_environment,
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
from example_topologies.coding_flow.task import kvstore_task
from substrate_command_line.interpreter import (
    OWN_PYTHONHOME,
    own_interpreter_env,
    release_python_home,
)
from tests.support.python_home import BUNDLE

ANY_FILE = {"a.txt": "x"}


def _sleepers(command):
    listed = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True, check=True)
    return [
        line for line in listed.stdout.splitlines() if command in line and "ps -axo" not in line
    ]


def test_each_named_block_of_a_reply_is_a_file():
    artifacts = parse_artifacts(kvstore_task().ci_good)

    assert set(artifacts) == {"store.py", "router.py"}
    assert "class Store" in artifacts["store.py"]
    assert "def handle" in artifacts["router.py"]


def test_a_file_may_be_named_inside_its_block():
    reply = "```python\n# path: a.py\n\nx = 1\n```\n\n```\nno name\n```"

    assert parse_artifacts(reply) == {"a.py": "x = 1"}


def test_a_candidate_may_not_bring_its_own_tests_or_settings():
    written = ["store.py", "test_store.py", "a/store_test.py", "conftest.py", "a/PyProject.toml"]

    assert list(sanitize_candidate_artifacts(dict.fromkeys(written, ""))) == ["store.py"]


@pytest.mark.parametrize(("draft", "passes"), [("ci_good", True), ("ci_bad", False)])
def test_the_gate_tells_a_right_program_from_a_wrong_one(draft, passes):
    task = kvstore_task()

    result = run_gate({**parse_artifacts(getattr(task, draft)), **task.fixtures}, task.gate)

    assert result.passed is passes
    assert (result.returncode == 0) is passes
    assert "passed in <t>s" in result.summary


@pytest.mark.parametrize(
    ("artifacts", "summary"),
    [
        ({}, "no artifacts: the candidate wrote no files"),
        ({"../escape.py": ""}, "candidate wrote a path outside the sandbox: '../escape.py'"),
    ],
)
def test_files_the_gate_cannot_take_are_refused(artifacts, summary):
    result = run_gate(artifacts, "true")

    assert (result.passed, result.returncode, result.summary) == (False, -1, summary)


def test_a_command_that_is_not_installed_is_said_to_be_missing():
    result = run_gate(ANY_FILE, "no-such-command-of-a-gate")

    assert (result.passed, result.returncode) == (False, 127)
    assert result.summary.startswith("gate tool not installed in this environment: ")


def test_the_gate_runs_in_the_environment_it_is_given():
    given = {"PATH": "/usr/bin:/bin", "GATE_MARK": "given"}

    assert run_gate(ANY_FILE, 'test "$GATE_MARK" = given', environment=given).passed
    assert not run_gate(ANY_FILE, 'test "$GATE_MARK" = given').passed


def test_color_in_a_gate_does_not_reach_the_summary():
    result = run_gate(ANY_FILE, r"printf '\033[1;32mAll checks passed!\033[0m\n'")

    assert result.passed
    assert "\x1b" not in result.summary
    assert result.summary == "All checks passed!"


def test_the_gate_does_not_ask_tools_for_color(monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("CLICOLOR_FORCE", "1")

    environment = gate_environment()

    assert environment["NO_COLOR"] == "1"
    assert "FORCE_COLOR" not in environment
    assert "CLICOLOR_FORCE" not in environment


@pytest.mark.parametrize("gate", ["sleep 8.{tag}; echo done", "sleep 8.{tag} & wait"])
def test_a_gate_that_runs_too_long_leaves_no_process_behind(gate):
    tag = str(time.monotonic_ns() % 10_000_000).zfill(7)

    result = run_gate(ANY_FILE, gate.format(tag=tag), timeout=1.0)

    deadline = time.monotonic() + 3
    while _sleepers(f"sleep 8.{tag}") and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not result.passed
    assert result.summary == "gate timed out after 1s"
    assert _sleepers(f"sleep 8.{tag}") == []


def test_a_group_that_ended_before_it_was_killed_is_still_a_time_out(monkeypatch):
    kill_group = os.killpg

    def kill_then_refuse(group, number):
        kill_group(group, number)
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(os, "killpg", kill_then_refuse)

    result = run_gate(ANY_FILE, "sleep 8", timeout=0.5)

    assert not result.passed
    assert result.summary == "gate timed out after 0.5s"


def test_the_gate_gets_the_python_home_back(released):
    assert gate_environment(own_interpreter_env())["PYTHONHOME"] == BUNDLE


def test_the_gate_gets_no_python_home_where_there_was_none(monkeypatch):
    monkeypatch.delenv("PYTHONHOME", raising=False)
    monkeypatch.delenv(OWN_PYTHONHOME, raising=False)

    release_python_home()

    assert OWN_PYTHONHOME not in os.environ
    assert "PYTHONHOME" not in gate_environment(own_interpreter_env())
