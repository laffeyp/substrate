# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a SWE-bench instance can be solved without the solver seeing its held-out tests."""

from __future__ import annotations

import ast
import re
from collections.abc import Mapping
from typing import Any

from research.swebench.utils import added_files

_DOTTED_NAME = re.compile(r"\(([\w.]+)\)")
_SHORTEST_DESCRIPTION = 12


class FirewallViolationError(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


def refuse_unscreened(instance: Mapping[str, Any]) -> None:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise FirewallViolationError(str(instance.get("instance_id", "?")), reason)


def firewall_check(instance: Mapping[str, Any]) -> tuple[bool, str]:
    test_patch = str(instance.get("test_patch", ""))
    shared = added_files(str(instance.get("patch", ""))) & added_files(test_patch)
    if shared:
        return (False, f"patch and test_patch share files (grade leak): {sorted(shared)}")
    leaked = [test for test in _failing_tests(instance) if not _is_added_by(test_patch, test)]
    if leaked:
        return (
            False,
            f"FAIL_TO_PASS tests not added by test_patch (pre-existing -> leak): {leaked[:3]}",
        )
    return (True, "firewall ok")


def _failing_tests(instance: Mapping[str, Any]) -> list[str]:
    tests = instance.get("FAIL_TO_PASS", [])
    return [str(test) for test in (ast.literal_eval(tests) if isinstance(tests, str) else tests)]


def _is_added_by(test_patch: str, test_id: str) -> bool:
    files = added_files(test_patch)
    if "::" in test_id:
        return test_id.split("::")[0] in files
    if any(f"/{file}".endswith(f"/{module}") for module in _modules_of(test_id) for file in files):
        return True
    return _is_described_in(test_patch, test_id.strip())


def _modules_of(test_id: str) -> list[str]:
    dotted = _DOTTED_NAME.search(test_id)
    if dotted is None:
        return []
    parts = dotted.group(1).split(".")
    modules = [parts]
    if len(parts) >= 2 and _is_class(parts[-1]):
        modules.append(parts[:-1])
    if len(parts) >= 3 and _is_class(parts[-2]) and not _is_class(parts[-1]):
        modules.append(parts[:-2])
    return ["/".join(module) + ".py" for module in modules]


def _is_class(name: str) -> bool:
    return name[:1].isupper()


def _is_described_in(test_patch: str, description: str) -> bool:
    if len(description) < _SHORTEST_DESCRIPTION:
        return False
    return any(
        line.startswith("+") and not line.startswith("+++") and description in line
        for line in test_patch.splitlines()
    )


__all__ = ["FirewallViolationError", "firewall_check", "refuse_unscreened"]
