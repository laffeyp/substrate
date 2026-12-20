# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate.examples.fanout_review` finds a new file whatever its name holds."""

import subprocess

import pytest

from substrate.examples.fanout_review import changed_files


def _git(repository, *arguments):
    subprocess.run(["git", "-C", str(repository), *arguments], check=True)


@pytest.fixture
def repository(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "calc.py").write_text("def divide(a, b):\n    return a / b\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    return tmp_path


@pytest.mark.parametrize(
    "name", ["plain.py", "my notes.py", "deep/plain.py", "deep/my notes.py", "naïve.py"]
)
def test_the_old_module_finds_a_new_file_by_any_name(repository, name):
    (repository / name).parent.mkdir(exist_ok=True)
    (repository / name).write_text("print('new here')\n")

    assert "print('new here')" in changed_files(repository, ref="HEAD")


@pytest.mark.parametrize("name", ["calc.py", "new.py"], ids=["a changed file", "a new file"])
def test_the_old_module_reviews_a_file_that_is_not_utf_8(repository, name):
    (repository / name).write_bytes(b"def caf\xe9():\n    return 1\n")

    assert "def caf\N{REPLACEMENT CHARACTER}():" in changed_files(repository, ref="HEAD")


def test_the_old_module_still_says_that_nothing_changed(repository):
    assert "no changes between HEAD" in changed_files(repository, ref="HEAD")
