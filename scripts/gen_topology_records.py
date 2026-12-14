# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Generate the committed CI-mode run records of the examples and the patterns that ship one.

SINGLE SOURCE: each record is generated from its CI configuration, the same zero-argument
factory its tests and `substrate run --topology-module` use, and is written beside its code:
`examples/ci_configurations.py` for the examples, `agents/patterns/code_review/ci_configuration.py`
for the code_review pattern, `research/swebench/solver/ci_configuration.py` for swebench_repair.

Regenerate with `uv run python scripts/gen_topology_records.py`. The wall-clock `t` varies per
generation (excluded from D-8 log-equivalence); the event SEQUENCE and the decision hashes are
stable (the tests assert those, not `t`).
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
