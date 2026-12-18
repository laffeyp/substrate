# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Clones a repo at a base commit and turns edits to it into a patch without test files."""

from __future__ import annotations

import re
import subprocess
import tempfile

_TEST_FILE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py|tests?\.py|conftest\.py)$")
_HDR_A = r'(?:a/(\S+)|"a/(.+?)")'
_HDR_B = r'(?:b/(\S+)|"b/(.+?)")'
_HDR = re.compile(rf"^diff --git {_HDR_A} {_HDR_B}$")


def _section_b_path(header_line: str) -> str | None:
    line = header_line.rstrip("\n")
    m = _HDR.match(line)
    if not m:
        return None
    return m.group(3) or m.group(4)


def is_test_file(path: str) -> bool:
    return _TEST_FILE.search(path) is not None


def graded_test_files(test_patch: str) -> set[str]:
    out: set[str] = set()
    for ln in test_patch.splitlines():
        for prefix in ("--- a/", "+++ b/"):
            if ln.startswith(prefix):
                p = ln[len(prefix) :].strip()
                if p and p != "dev/null":
                    out.add(p)
    return out


def filter_diff(diff: str, *, drop_files: frozenset[str] = frozenset()) -> str:
    if not diff.strip():
        return diff
    out: list[str] = []
    keep = True
    for line in diff.splitlines(keepends=True):
        if line.startswith("diff --git "):
            path = _section_b_path(line)
            keep = path is not None and path not in drop_files and not is_test_file(path)
        if keep:
            out.append(line)
    return "".join(out)


def workspace_diff(
    repo_dir: str, *, base_ref: str = "HEAD", drop_files: frozenset[str] = frozenset()
) -> str:
    subprocess.run(["git", "-C", repo_dir, "add", "-A"], capture_output=True, check=False)
    diff = subprocess.run(
        ["git", "-C", repo_dir, "diff", "--cached", base_ref],
        capture_output=True,
        text=True,
        check=False,
    )
    return filter_diff(diff.stdout, drop_files=drop_files)


def host_clone(source: str, base_commit: str) -> str:
    d = tempfile.mkdtemp(prefix="swe-ws-")
    subprocess.run(["git", "clone", "--quiet", source, d], check=True)
    subprocess.run(["git", "-C", d, "checkout", "--quiet", base_commit], check=True)
    subprocess.run(["git", "-C", d, "remote", "remove", "origin"], capture_output=True, check=False)
    return d


__all__ = ["is_test_file", "graded_test_files", "filter_diff", "workspace_diff", "host_clone"]
