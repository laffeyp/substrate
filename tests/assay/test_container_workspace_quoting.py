# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`ContainerWorkspace.read_file` / `write_file` quote the model-chosen path before it reaches a shell.

No Docker: `subprocess.run` is replaced so `docker exec <cid> bash -lc <script>` runs the script under a
real local `bash -c`, and `docker cp <src> <cid>:<dst>` copies on the host. The testbed is a temp directory,
so a path that escapes quoting would run as shell and leave a file behind.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from research.swebench import container as swebench_container
from research.swebench.container import ContainerWorkspace

_real_run = subprocess.run


def _fake_docker(argv, **kwargs):
    if argv[:2] == ["docker", "exec"]:
        return _real_run(["bash", "-c", argv[-1]], **kwargs)
    if argv[:2] == ["docker", "cp"]:
        dst = argv[3].split(":", 1)[1]
        shutil.copy(argv[2], dst)
        return subprocess.CompletedProcess(argv, 0, "", "")
    raise AssertionError(f"unexpected command {argv}")


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch) -> ContainerWorkspace:
    monkeypatch.setattr(swebench_container.subprocess, "run", _fake_docker)
    workspace = ContainerWorkspace("x__x-1", image="unused", testbed=str(tmp_path))
    workspace._cid = "cid"
    return workspace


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
