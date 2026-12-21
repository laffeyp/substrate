# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Picks the regression test files unrelated to a patch, and builds their test command."""

from __future__ import annotations

import os
from collections import Counter
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from research.swebench.solver.docker_test_runner import build_regression_command
from research.swebench.utils import touched_files


class RegressionRun(NamedTuple):
    command: str
    files: frozenset[str] | None


def is_test_module(path: str) -> bool:
    base = os.path.basename(path)
    if not base.endswith(".py") or base == "__init__.py":
        return False
    return base.startswith("test_") or base.endswith("_test.py")


def canonical_test_modules(test_modules: list[str] | set[str]) -> list[str]:
    if not test_modules:
        return []
    modules_in = Counter(path.split("/")[0] for path in test_modules)
    largest = max(sorted(modules_in), key=modules_in.__getitem__)
    return sorted(path for path in test_modules if path.split("/")[0] == largest)


def discover_test_modules(repo_files: list[str] | set[str]) -> list[str]:
    return canonical_test_modules([p for p in repo_files if is_test_module(p)])


def patch_touched_files(model_patch: str) -> set[str]:
    return touched_files(model_patch)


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
