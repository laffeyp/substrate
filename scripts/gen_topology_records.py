# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.

Usage:
    uv run python scripts/gen_topology_records.py

It takes no arguments. It runs each topology from its CI configuration and replaces the record
beside its code, the swebench_repair record under research/swebench/solver/records included. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

from substrate import Runtime, Topology

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

SWEBENCH_REPAIR_RECORD = REPO / "research" / "swebench" / "solver" / "records" / "ci_mode.record"


def record_sources() -> dict[str, tuple[Callable[[], Topology], Path]]:
    from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    sources = {name: (factory, record_path(name)) for name, factory in CI_CONFIGURATIONS.items()}
    sources["code_review"] = (ci_configuration, RECORD)
    sources["swebench_repair"] = (swebench_repair_ci, SWEBENCH_REPAIR_RECORD)
    return dict(sorted(sources.items()))


async def main() -> None:
    sources = record_sources()
    for factory, root in sources.values():
        if root.exists():
            shutil.rmtree(root)
        root.parent.mkdir(parents=True, exist_ok=True)
        await Runtime(root).run(factory())
    for root in {root.parent.parent for _, root in sources.values()}:
        for lock in root.rglob(".lock"):
            lock.unlink()
    print(f"wrote CI-mode records for {len(sources)} topologies beside their code")


if __name__ == "__main__":
    asyncio.run(main())
