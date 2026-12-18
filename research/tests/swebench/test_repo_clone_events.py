# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the events the repository clone cache writes to stderr on a hit and a failed clone."""

from __future__ import annotations

import json
import subprocess


def _load_events(captured: str) -> list[dict]:
    events = []
    for line in captured.splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("boundary") == "repo_clone":
            events.append(obj)
    return events


def test_cache_hit_emits_requested_and_cached(tmp_path, capsys, monkeypatch):
    from research.swebench import suite as swebench_suite

    fake_cache = tmp_path / "swe-mothers"
    fake_cache.mkdir(parents=True)
    fake_mother = fake_cache / "octocat__hello.git"
    fake_mother.mkdir()

    monkeypatch.setattr(swebench_suite, "_MOTHER_CACHE_ROOT", fake_cache)

    returned = swebench_suite._mother_clone("octocat/hello")
    assert returned == fake_mother

    captured = capsys.readouterr()
    events = _load_events(captured.err)
    kinds = [e["kind"] for e in events]
    assert kinds == ["RepoCloneRequested", "RepoCloneCached"], (
        f"expected [Requested, Cached] on cache hit; got {kinds}"
    )
    assert events[0]["payload"]["repo"] == "octocat/hello"
    assert events[1]["payload"]["mother_path"] == str(fake_mother)
    assert events[1]["payload"]["wall_ms"] >= 0


def test_cache_miss_failure_emits_requested_and_failed(tmp_path, capsys, monkeypatch):
    from research.swebench import suite as swebench_suite

    fake_cache = tmp_path / "swe-mothers-miss"
    fake_cache.mkdir(parents=True)
    monkeypatch.setattr(swebench_suite, "_MOTHER_CACHE_ROOT", fake_cache)

    real_run = subprocess.run

    def fake_run(cmd, *args, **kwargs):
        if (
            isinstance(cmd, list)
            and len(cmd) >= 4
            and cmd[:4] == ["git", "clone", "--bare", "--quiet"]
        ):
            raise subprocess.CalledProcessError(128, cmd, output=b"", stderr=b"fake network fail")
        return real_run(cmd, *args, **kwargs)

    monkeypatch.setattr(swebench_suite.subprocess, "run", fake_run)

    try:
        swebench_suite._mother_clone("nonexistent/nope-nope")
    except subprocess.CalledProcessError:
        pass
    else:
        raise AssertionError("expected CalledProcessError to propagate")

    captured = capsys.readouterr()
    events = _load_events(captured.err)
    kinds = [e["kind"] for e in events]
    assert kinds == ["RepoCloneRequested", "RepoCloneFailed"], (
        f"expected [Requested, Failed] on cache miss + fetch fail; got {kinds}"
    )
    assert "error" in events[1]["payload"]
    assert events[1]["payload"]["wall_ms"] >= 0
