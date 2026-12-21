# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""

from __future__ import annotations

import subprocess

from research.swebench.solver.docker_test_runner import DockerTestRunner


def _docker_raises(monkeypatch, error):
    def raises(*_arguments, **_options):
        raise error

    monkeypatch.setattr(subprocess, "run", raises)


def test_normal_exit_emits_requested_and_exited(monkeypatch, boundary_events):
    commands = []

    def docker(command, **_options):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, "test ok", "")

    monkeypatch.setattr(subprocess, "run", docker)

    assert DockerTestRunner("test:img", timeout=60).run("", "pytest -q") == (0, "test ok")

    requested, exited = boundary_events("container")
    assert [requested["kind"], exited["kind"]] == ["ContainerRequested", "ContainerExited"]
    assert requested["payload"] == {"image": "test:img", "patch_bytes": 0, "timeout_s": 60}
    assert exited["payload"]["exit_code"] == 0
    assert exited["payload"]["wall_ms"] >= 0
    assert commands[0][:5] == ["docker", "run", "--rm", "--platform", "linux/amd64"]
    assert commands[0][-4:] == ["test:img", "bash", "-lc", "cd /testbed && pytest -q"]


def test_a_patch_is_applied_before_the_tests(monkeypatch):
    commands = []

    def docker(command, **_options):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", docker)

    DockerTestRunner("test:img").run("diff --git a/x b/x\n", "pytest -q")

    assert commands[0][-1] == "cd /testbed && git apply -v /sol/patch.diff && pytest -q"


def test_timeout_emits_requested_and_killed(monkeypatch, boundary_events):
    _docker_raises(monkeypatch, subprocess.TimeoutExpired(cmd="docker run ...", timeout=1))

    returncode, output = DockerTestRunner("test:img", timeout=1).run("", "pytest -q")

    assert (returncode, output) == (124, "docker run timed out after 1s")
    requested, killed = boundary_events("container")
    assert [requested["kind"], killed["kind"]] == ["ContainerRequested", "ContainerKilled"]
    assert killed["payload"]["reason"] == "timed_out"


def test_start_failure_emits_requested_and_killed_docker_error(monkeypatch, boundary_events):
    _docker_raises(monkeypatch, OSError("docker daemon not reachable"))

    returncode, _output = DockerTestRunner("test:img", timeout=60).run("", "pytest -q")

    assert returncode == 125
    requested, killed = boundary_events("container")
    assert [requested["kind"], killed["kind"]] == ["ContainerRequested", "ContainerKilled"]
    assert killed["payload"]["reason"] == "docker_error"
    assert "docker daemon" in killed["payload"]["detail"]
