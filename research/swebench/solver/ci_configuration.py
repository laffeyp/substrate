# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from research.swebench.solver.assemble import swebench_repair_topology
from substrate import Topology, substrate_home

_COMMIT_AS_CI = ["-c", "user.email=ci@substrate", "-c", "user.name=ci", "commit", "-q", "-m"]


def swebench_repair_ci() -> Topology:
    return swebench_repair_topology(
        base_checkout=str(_fixture_repository()),
        issue="off-by-one in f",
        repo_skeleton="m.py\n",
        known_files={"m.py"},
        n=2,
        max_rounds=1,
    )


def _fixture_repository() -> Path:
    root = _fixture_root()
    root.mkdir(parents=True, exist_ok=True)
    (root / "m.py").write_text("def f(x):\n    return x\n")
    if not (root / ".git").exists():
        for command in (["init", "-q"], ["add", "."], [*_COMMIT_AS_CI, "init"]):
            subprocess.run(["git", *command], cwd=root, check=True)
    return root


def _fixture_root() -> Path:
    override = os.environ.get("SUBSTRATE_CI_FIXTURE_ROOT")
    fixtures = Path(override) if override else substrate_home() / "ci-fixtures"
    return fixtures / "swebench_repair"
