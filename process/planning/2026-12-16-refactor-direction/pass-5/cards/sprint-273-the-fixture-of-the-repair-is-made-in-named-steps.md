---
id: 273
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 273 — the fixture of the repair is made in named steps

## scope

`ci_configuration.py` of the solver imports `substrate_home` at its top, and makes its fixture repository in one function.

## prerequisites

- 009 (leaves `substrate_home` a public name of `substrate`)

## context_files

- `../standards/python-form.md`, rules 9 and 14
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/ci_configuration.py`
- `research/tests/swebench/solver/test_bundled_swebench_repair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `swebench_repair_ci()` takes nothing and gives the topology it gives today. `scripts/gen_topology_records.py` calls it by that name.
- The fixture is at `SUBSTRATE_CI_FIXTURE_ROOT`, or under `substrate_home()` without it, and is committed once.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/ci_configuration.py`

### Edits

**`research/swebench/solver/ci_configuration.py`**, the whole file. New:

```python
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
```

### Content assertions

- `sh -c '! grep -nE "^ +(from|import) " research/swebench/solver/ci_configuration.py'`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py swebench_repair` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver` returns 0

## observation contract

The repair topology is run again from this configuration and compared with its committed record.

## rules

- 9: the import stands at the top.
- 14: the factory names its steps, and one function makes the repository.

## done criteria

The configuration breaks no code of the standard.

## notes

Card 274 changes the name of the topology in this file by its command.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, one concept.
