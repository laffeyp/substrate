# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Writes the deterministic run records of the three reference walkthroughs.

Usage:
    uv run python scripts/gen_walkthrough_records.py

It takes no arguments. It deletes the whole folder docs/walkthroughs/records, its README.md
included, and writes the records there again. The wall-clock `t`, the run id and the instance ids
differ on each run; the event sequence is stable.
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from pathlib import Path

from substrate.models.deterministic_responder import DeterministicResponder
from substrate.runtime.execution import Runtime

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
RECORDS = REPO / "docs" / "walkthroughs" / "records"


async def _gen_r1(root: Path) -> None:
    from substrate.examples.spec_references.ensemble import ensemble_topology

    members = {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris", "Lyon", "Nice"]) for i in range(5)
    }
    topo = ensemble_topology(
        "Capital of France?",
        members=members,
        adjudicator=DeterministicResponder(seed=99, menu=["m0", "m1", "m2"]),
        quorum=3,
        deterministic=True,
    )
    await Runtime(root).run(topo)


async def _gen_r2(root: Path) -> None:
    from substrate.examples.spec_references.pipeline import operator_override, pipeline_topology

    topo = pipeline_topology(
        ["alpha", "beta", "gamma", "delta"],
        transform_model=DeterministicResponder(seed=0),
        fault_row=1,
        hard_fault_row=2,
        malformed_row=3,
        deterministic=True,
    )
    await Runtime(root, persistent=True).run(topo)
    await Runtime(root, persistent=True).resume(topo, resume_event=operator_override(row=2))


async def _gen_r3(outer: Path, inner: Path) -> None:
    from substrate.examples.spec_references.codesynth import codesynth_composed_topology

    chunks = ["def add(a, b):\n", "    return a + b\n", "def mul(a, b):\n    return a * b\n"]
    topo = codesynth_composed_topology(chunks, str(inner), deterministic=True)
    await Runtime(outer).run(topo)


async def main() -> None:
    if RECORDS.exists():
        shutil.rmtree(RECORDS)
    RECORDS.mkdir(parents=True)
    await _gen_r1(RECORDS / "r1")
    await _gen_r2(RECORDS / "r2")
    await _gen_r3(RECORDS / "r3", RECORDS / "r3-inner")
    for lock in RECORDS.rglob(".lock"):
        lock.unlink()
    print(f"wrote CI-mode records under {RECORDS}")


if __name__ == "__main__":
    asyncio.run(main())
