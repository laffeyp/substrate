# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that ContainerWorkspace quotes the paths it reads and writes before a shell sees them."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest

from research.swebench.container import ContainerWorkspace

_real_run = subprocess.run


class _Docker:
    def __init__(self) -> None:
        self.commands: list[list[str]] = []

    def run(self, command, **options):
        self.commands.append(command)
        verb = command[1]
        if verb == "exec" and "git for-each-ref" not in command[-1]:
            return _real_run(["bash", "-c", command[-1]], **options)
        if verb == "cp":
            shutil.copy(command[2], command[3].split(":", 1)[1])
        return subprocess.CompletedProcess(command, 0, "container-1\n", "")


@pytest.fixture
def docker(monkeypatch) -> _Docker:
    docker = _Docker()
    monkeypatch.setattr(subprocess, "run", docker.run)
    return docker


@pytest.fixture
def workspace(tmp_path: Path, docker: _Docker) -> Iterator[ContainerWorkspace]:
    with ContainerWorkspace("x__x-1", image="unused", testbed=str(tmp_path)) as workspace:
        yield workspace


def test_a_workspace_is_a_container_without_a_network_that_is_removed(docker, tmp_path):
    with ContainerWorkspace("x__x-1", testbed=str(tmp_path)):
        pass

    started, cleaned, removed = docker.commands
    assert started[:3] == ["docker", "run", "-d"]
    assert started[started.index("--network") + 1] == "none"
    assert "swebench/sweb.eval.x86_64.x_1776_x-1:latest" in started
    assert "git remote remove" in cleaned[-1]
    assert removed == ["docker", "rm", "-f", "container-1"]


def test_a_workspace_that_was_not_started_runs_nothing(docker):
    with pytest.raises(RuntimeError, match="not started"):
        ContainerWorkspace("x__x-1").exec("ls")

    assert docker.commands == []


def test_read_file_with_shell_metacharacters_reads_nothing_and_creates_no_file(
    workspace: ContainerWorkspace, tmp_path: Path
) -> None:
    (tmp_path / "f").write_text("secret")
    assert workspace.read_file("f; touch x") == ""
    assert not (tmp_path / "x").exists()


def test_read_file_reads_a_path_with_a_space(workspace: ContainerWorkspace, tmp_path: Path) -> None:
    (tmp_path / "a b.txt").write_text("spaced")
    assert workspace.read_file("a b.txt") == "spaced"


def test_write_file_with_shell_metacharacters_creates_only_the_named_file(
    workspace: ContainerWorkspace, tmp_path: Path
) -> None:
    workspace.write_file("d; touch x/f", "body")
    assert not (tmp_path / "x").exists()
    assert (tmp_path / "d; touch x" / "f").read_text() == "body"


def test_write_file_creates_parent_directories_for_a_path_with_a_space(
    workspace: ContainerWorkspace, tmp_path: Path
) -> None:
    workspace.write_file("my dir/sub/f.py", "x = 1")
    assert (tmp_path / "my dir" / "sub" / "f.py").read_text() == "x = 1"
