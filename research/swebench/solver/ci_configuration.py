# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from research.swebench.solver.assemble import swebench_repair_topology
from substrate import Topology


def _fixture_root() -> Path:
    override = os.environ.get("SUBSTRATE_CI_FIXTURE_ROOT")
    if override:
        return Path(override) / "swebench_repair"
    from substrate import substrate_home

    return substrate_home() / "ci-fixtures" / "swebench_repair"


def _ensure_fixture(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    module = root / "m.py"
    module.write_text("def f(x):\n    return x\n")
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "add", "."], cwd=root, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.email=ci@substrate",
                "-c",
                "user.name=ci",
                "commit",
                "-q",
                "-m",
                "init",
            ],
            cwd=root,
            check=True,
        )


def swebench_repair_ci() -> Topology:
    root = _fixture_root()
    _ensure_fixture(root)
    return swebench_repair_topology(
        base_checkout=str(root),
        issue="off-by-one in f",
        repo_skeleton="m.py\n",
        known_files={"m.py"},
        n=2,
        max_rounds=1,
    )
