# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Clones a repo at a base commit and turns edits to it into a patch without test files."""

from __future__ import annotations

import re
import subprocess
import tempfile

from research.swebench.utils import touched_files

_TEST_FILE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py|tests?\.py|conftest\.py)$")
_OLD_NAME = r'(?:a/(\S+)|"a/(.+?)")'
_NEW_NAME = r'(?:b/(\S+)|"b/(.+?)")'
_HEADER = re.compile(rf"^diff --git {_OLD_NAME} {_NEW_NAME}$")


def is_test_file(path: str) -> bool:
    return _TEST_FILE.search(path) is not None


def graded_test_files(test_patch: str) -> set[str]:
    return touched_files(test_patch)


def without_graded_tests(patch: str, test_patch: str) -> str:
    return filter_diff(patch, drop_files=frozenset(graded_test_files(test_patch)))


def filter_diff(diff: str, *, drop_files: frozenset[str] = frozenset()) -> str:
    if not diff.strip():
        return diff
    kept: list[str] = []
    is_kept = True
    for line in diff.splitlines(keepends=True):
        if line.startswith("diff --git "):
            path = _new_name(line)
            is_kept = path is not None and path not in drop_files and not is_test_file(path)
        if is_kept:
            kept.append(line)
    return "".join(kept)


def staged_diff(repo_dir: str, *, base_reference: str = "HEAD") -> str:
    subprocess.run(["git", "-C", repo_dir, "add", "-A"], capture_output=True, check=False)
    return subprocess.run(
        ["git", "-C", repo_dir, "diff", "--cached", base_reference],
        capture_output=True,
        text=True,
        check=False,
    ).stdout


def workspace_diff(
    repo_dir: str, *, base_ref: str = "HEAD", drop_files: frozenset[str] = frozenset()
) -> str:
    return filter_diff(staged_diff(repo_dir, base_reference=base_ref), drop_files=drop_files)


def host_clone(source: str, base_commit: str) -> str:
    clone = tempfile.mkdtemp(prefix="swe-ws-")
    subprocess.run(["git", "clone", "--quiet", source, clone], check=True)
    subprocess.run(["git", "-C", clone, "checkout", "--quiet", base_commit], check=True)
    subprocess.run(
        ["git", "-C", clone, "remote", "remove", "origin"], capture_output=True, check=False
    )
    return clone


def _new_name(header: str) -> str | None:
    names = _HEADER.match(header.rstrip("\n"))
    return None if names is None else names.group(3) or names.group(4)


__all__ = [
    "is_test_file",
    "graded_test_files",
    "without_graded_tests",
    "filter_diff",
    "staged_diff",
    "workspace_diff",
    "host_clone",
]
