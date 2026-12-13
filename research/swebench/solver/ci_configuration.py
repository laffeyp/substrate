# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""CI-mode factory for `swebench_repair_topology` — Sprint 188 (roadmap v2 S2 part 2 of 2).

`bundled.py`'s zero-arg factories construct fully-configured topologies with deterministic
responders so `substrate run --topology <name>` works with no network and produces a
byte-stable record. `swebench_repair` requires a git checkout on disk (the SEARCH/REPLACE
applier clones the base and applies edits); the factory below creates a fixture repo at a
deterministic path so the recorded run is stable across regenerations.

The fixture path defaults to `~/.substrate/ci-fixtures/swebench_repair/`. Override with
`SUBSTRATE_CI_FIXTURE_ROOT`. The factory writes the fixture idempotently: first call
initializes the repo, subsequent calls reuse it. `git init` runs once; `git commit` runs once.
"""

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
