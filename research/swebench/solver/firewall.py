# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The solver's input rule: the held-out tests never reach the solver.

`firewall_check` decides, from the instance's own data, whether a SWE-bench instance can be solved
without the solver seeing the tests that grade it; `FirewallViolation` is the typed refusal. Both
lived in `research.swebench.harness` until the solver topology
imported them from assay while assay imported the solver, a package cycle. The rule belongs to
the solver's inputs; assay imports it from here.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class FirewallViolation(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


def firewall_check(instance: Mapping[str, Any]) -> tuple[bool, str]:
    import ast
    import re

    def _added_files(diff: str) -> set[str]:
        return {
            ln[6:] for ln in diff.splitlines() if ln.startswith("+++ b/") and ln[6:] != "dev/null"
        }

    def _f2p_in_test_patch(test_id: str, tp_files: set[str]) -> bool:
        if "::" in test_id:
            return test_id.split("::")[0] in tp_files
        m = re.search(r"\(([\w.]+)\)", test_id)
        if m:
            parts = m.group(1).split(".")
            candidates: list[str] = []
            if len(parts) >= 3 and parts[-2][:1].isupper() and not parts[-1][:1].isupper():
                candidates.append("/".join(parts[:-2]) + ".py")
            if len(parts) >= 2 and parts[-1][:1].isupper():
                candidates.append("/".join(parts[:-1]) + ".py")
            candidates.append("/".join(parts) + ".py")

            for derived in candidates:
                for f in tp_files:
                    if f == derived or f.endswith("/" + derived):
                        return True

        tp_text = str(instance.get("test_patch", ""))
        needle = test_id.strip()
        if len(needle) < 12:
            return False
        for line in tp_text.splitlines():
            if line.startswith("+") and not line.startswith("+++") and needle in line:
                return True
        return False

    patch_files = _added_files(str(instance.get("patch", "")))
    tp_files = _added_files(str(instance.get("test_patch", "")))
    f2p_raw = instance.get("FAIL_TO_PASS", [])
    f2p = ast.literal_eval(f2p_raw) if isinstance(f2p_raw, str) else list(f2p_raw)

    shared = patch_files & tp_files
    if shared:
        return (False, f"patch and test_patch share files (grade leak): {sorted(shared)}")
    leaked = [str(t) for t in f2p if not _f2p_in_test_patch(str(t), tp_files)]
    if leaked:
        return (
            False,
            f"FAIL_TO_PASS tests not added by test_patch (pre-existing -> leak): {leaked[:3]}",
        )
    return (True, "firewall ok")


__all__ = ["FirewallViolation", "firewall_check"]
