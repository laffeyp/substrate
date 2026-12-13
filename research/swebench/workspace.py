# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench workspace adapter — turn ANY topology's edits to a repo checkout into a
model_patch.

This is the whole bridge between "a topology that codes" and SWE-bench: the topology changes a
checkout of the repo at base_commit (however it codes), and `git diff` of the checkout IS the patch
the official grader runs. It is environment-independent — the official harness (`run_swebench`)
applies the diff in its OWN fresh container, so the diff STRING is the only thing that crosses the
boundary. Two backends fill the workspace and both end here at `workspace_diff`: a host clone
(`host_clone`, this module) and a live instance container (later). The topology never needs to know
anything about SWE-bench.

DROP THE GRADE'S TEST FILES (the sharp gotcha + the inflation guard): the grader re-applies the
held-out `test_patch` ON TOP of the model_patch and re-runs the graded tests. A topology's edit to a
graded test file is BANNED two ways: (1) a file `test_patch` also touches collides at apply time →
false not-resolved;
(2) a file holding a graded test could be WEAKENED → a false resolve. The SEMANTIC drop set is the
    files
`test_patch` touches (`graded_test_files`); a name-based `is_test_file` is a backstop for
pre-existing test files the model shouldn't touch (incl. Django's bare `tests.py`). Build/config
edits are KEPT — a real fix may legitimately touch setup.py/pyproject. Dropping only ever DEFLATES a
patch, never fakes one.
"""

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
