# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which changes of a repository the fan-out review finds, and that its command runs."""

import subprocess

import pytest

from example_topologies.fanout_review import ReviewSubject
from example_topologies.fanout_review.command_line import MAX_DIFF_CHARS, changed_files, main
from example_topologies.code_review.topology import VerdictRendered
from example_topologies.recorded_events import recorded


def _git(repository, *arguments):
    command = ["git", "-C", str(repository), *arguments]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repository(tmp_path):
    folder = tmp_path / "repository"
    folder.mkdir()
    _git(folder, "init", "-q")
    _git(folder, "config", "user.email", "t@t")
    _git(folder, "config", "user.name", "t")
    (folder / "calc.py").write_text("def divide(a, b):\n    return a / b\n")
    _git(folder, "add", "-A")
    _git(folder, "commit", "-qm", "init")
    (folder / "calc.py").write_text("def divide(a, b):\n    return a / b  # no zero guard\n")
    return folder


def test_a_changed_file_is_found_and_left_as_it_was(repository):
    before = _git(repository, "status", "--porcelain")

    assert "no zero guard" in changed_files(repository, "HEAD")
    assert _git(repository, "status", "--porcelain") == before


@pytest.mark.parametrize("name", ["notes.py", "my notes.py", "naïve.py", 'a "quoted" name.py'])
def test_a_new_file_is_found_by_any_name(repository, name):
    (repository / name).write_text("def leak(password):\n    print(password)\n")

    assert "print(password)" in changed_files(repository, "HEAD")


@pytest.mark.parametrize("name", ["calc.py", "new.py"], ids=["a changed file", "a new file"])
def test_a_file_that_is_not_utf_8_is_reviewed(repository, name):
    (repository / name).write_bytes(b"def caf\xe9():\n    return 1\n")

    changes = changed_files(repository, "HEAD")

    assert "def caf\N{REPLACEMENT CHARACTER}():" in changes
    assert "return 1" in changes


def test_a_repository_without_changes_says_so(repository):
    _git(repository, "commit", "-qam", "change")

    assert "no changes between HEAD" in changed_files(repository, "HEAD")


def test_a_long_diff_is_cut_and_says_so(repository):
    (repository / "big.py").write_text("# " + "z" * 2 * MAX_DIFF_CHARS + "\n")

    changes = changed_files(repository, "HEAD")

    assert len(changes) < MAX_DIFF_CHARS + 100
    assert "truncated" in changes


def test_a_folder_that_is_no_repository_is_an_error(tmp_path):
    with pytest.raises(subprocess.CalledProcessError):
        changed_files(tmp_path / "nowhere", "HEAD")


def test_the_command_reviews_the_repository_it_is_given(repository, tmp_path):
    flags = ["--repository", str(repository), "--ref", "HEAD", "--root", str(tmp_path / "run")]

    assert main(flags) == 0

    (subject,) = recorded(tmp_path / "run", ReviewSubject)
    assert "no zero guard" in subject.content
    assert len(recorded(tmp_path / "run", VerdictRendered)) == 1


def test_the_quorum_is_the_number_of_critiques_the_judge_reads(repository, tmp_path):
    flags = ["--repository", str(repository), "--ref", "HEAD", "--root", str(tmp_path / "run")]

    main([*flags, "--quorum", "5"])

    (verdict,) = recorded(tmp_path / "run", VerdictRendered)
    assert verdict.n_critiques == 5
