# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the events the repository clone cache writes to stderr on a hit, a clone and a failure."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from research.swebench.suite import mother_clone


def test_cache_hit_emits_requested_and_cached(tmp_path, boundary_events):
    cached = tmp_path / "octocat__hello.git"
    cached.mkdir()

    assert mother_clone("octocat/hello", tmp_path) == cached

    requested, found = boundary_events("repo_clone")
    assert [requested["kind"], found["kind"]] == ["RepoCloneRequested", "RepoCloneCached"]
    assert requested["payload"] == {"repo": "octocat/hello"}
    assert found["payload"]["mother_path"] == str(cached)
    assert found["payload"]["wall_ms"] >= 0


def test_cache_miss_clones_the_repository_once(tmp_path, monkeypatch, boundary_events):
    commands = []

    def git(command, **_options):
        commands.append(command)
        Path(command[-1]).mkdir()
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", git)

    assert mother_clone("octocat/hello", tmp_path) == tmp_path / "octocat__hello.git"
    assert mother_clone("octocat/hello", tmp_path) == tmp_path / "octocat__hello.git"

    assert len(commands) == 1
    assert commands[0][:4] == ["git", "clone", "--bare", "--quiet"]
    assert "https://github.com/octocat/hello" in commands[0]
    _requested, cloned, _requested_again, _found = boundary_events("repo_clone")
    assert cloned["kind"] == "RepoCloned"
    assert cloned["payload"]["fetch_ms"] >= 0


def test_cache_miss_failure_emits_requested_and_failed(tmp_path, monkeypatch, boundary_events):
    def git(command, **_options):
        raise subprocess.CalledProcessError(128, command)

    monkeypatch.setattr(subprocess, "run", git)

    with pytest.raises(subprocess.CalledProcessError):
        mother_clone("nonexistent/nope-nope", tmp_path)

    requested, failed = boundary_events("repo_clone")
    assert [requested["kind"], failed["kind"]] == ["RepoCloneRequested", "RepoCloneFailed"]
    assert failed["payload"]["error"] == "git clone --bare failed rc=128"
    assert failed["payload"]["wall_ms"] >= 0
