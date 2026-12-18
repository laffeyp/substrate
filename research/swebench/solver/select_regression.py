# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Picks the regression test files unrelated to a patch, and builds their test command."""

from __future__ import annotations

import os
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from research.swebench.solver.docker_test_runner import build_regression_command


class RegressionRun(NamedTuple):
    command: str
    files: frozenset[str] | None


def is_test_module(path: str) -> bool:
    base = os.path.basename(path)
    if not base.endswith(".py") or base == "__init__.py":
        return False
    return base.startswith("test_") or base.endswith("_test.py")


def canonical_test_modules(test_modules: list[str] | set[str]) -> list[str]:
    mods = list(test_modules)
    if not mods:
        return []
    counts: dict[str, int] = {}
    for p in mods:
        counts[p.split("/")[0]] = counts.get(p.split("/")[0], 0) + 1
    top = max(sorted(counts), key=lambda k: counts[k])
    return sorted(p for p in mods if p.split("/")[0] == top)


def discover_test_modules(repo_files: list[str] | set[str]) -> list[str]:
    return canonical_test_modules([p for p in repo_files if is_test_module(p)])


def patch_touched_files(model_patch: str) -> set[str]:
    out: set[str] = set()
    for ln in model_patch.splitlines():
        for prefix in ("--- a/", "+++ b/"):
            if ln.startswith(prefix):
                path = ln[len(prefix) :].strip()
                if path and path != "dev/null":
                    out.add(path)
    return out


def _module_stem(path: str) -> str:
    base = os.path.basename(path)
    if base.endswith(".py"):
        base = base[:-3]
    if base.startswith("test_"):
        base = base[len("test_") :]
    elif base.endswith("_test"):
        base = base[: -len("_test")]
    return base


def related_test_files(test_files: list[str] | set[str], touched: set[str]) -> set[str]:
    touched_dirs = {os.path.dirname(p) for p in touched}
    touched_stems = {_module_stem(p) for p in touched}
    related: set[str] = set()
    for tf in test_files:
        if tf in touched:
            related.add(tf)
        elif os.path.dirname(tf) in touched_dirs:
            related.add(tf)
        elif _module_stem(tf) in touched_stems:
            related.add(tf)
    return related


def proximity_regression_files(
    test_files: list[str] | set[str], touched: set[str], *, exclude: set[str]
) -> list[str]:
    related = related_test_files(test_files, touched)
    return sorted(tf for tf in test_files if tf not in related and tf not in exclude)


def exclude_delta(
    test_files: list[str] | set[str], touched: set[str], *, exclude: set[str]
) -> list[str]:
    proximity_kept = set(test_files) - related_test_files(test_files, touched)
    return sorted(proximity_kept & set(exclude))


def make_regression_planner(
    spec: Mapping[str, Any],
    repo_test_files: list[str] | set[str],
    *,
    exclude: set[str],
) -> Callable[[str], RegressionRun]:
    files = list(repo_test_files)

    def plan(model_patch: str) -> RegressionRun:
        touched = patch_touched_files(model_patch)
        regression = proximity_regression_files(files, touched, exclude=exclude)
        return RegressionRun(build_regression_command(spec, regression), frozenset(regression))

    return plan
