# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.

Usage:
    uv run python scripts/gen_topology_records.py [NAME ...]

NAME is a topology: `example_topologies.debate` is the one in `example_topologies/debate/`. The
others are `code_review` and `swebench_repair`. With no NAME all are run. Each run starts from the
topology's CI configuration, and the new records take the place of those in its `records/` folder.
The wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is
stable.
"""

from __future__ import annotations

import argparse
import asyncio
import shutil
import sys
from collections.abc import Awaitable, Callable, Mapping, Sequence
from importlib import import_module
from pathlib import Path

from substrate import RunResult, Topology

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

SWEBENCH_REPAIR_RECORD = REPO / "research" / "swebench" / "solver" / "records" / "ci_mode.record"

RecordedRun = Callable[[Path], Awaitable[RunResult]]


class RecordSource:
    def __init__(self, folder: Path, runs: Mapping[str, RecordedRun]) -> None:
        self.folder = folder
        self._runs = runs

    async def write(self, folder: Path) -> None:
        for configuration, run in self._runs.items():
            await run(folder / f"{configuration}.record")
        for lock in folder.rglob(".lock"):
            lock.unlink()

    async def rewrite(self) -> None:
        for record in self.folder.glob("*.record"):
            shutil.rmtree(record)
        await self.write(self.folder)


def _topology_source(factory: Callable[[], Topology], record: Path) -> RecordSource:
    async def run(record_root: Path) -> RunResult:
        return await factory().run(record_root)

    return RecordSource(record.parent, {record.stem: run})


def example_sources(package: Path) -> dict[str, RecordSource]:
    sources = {}
    for path in sorted(package.glob("*/ci_configuration.py")):
        name = f"{package.name}.{path.parent.name}"
        configuration = import_module(f"{name}.ci_configuration")
        sources[name] = RecordSource(configuration.RECORDS, configuration.RUNS)
    return sources


def record_sources() -> dict[str, RecordSource]:
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    return {
        "code_review": _topology_source(ci_configuration, RECORD),
        "swebench_repair": _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD),
    } | example_sources(REPO / "example_topologies")


def chosen_sources(names: Sequence[str]) -> dict[str, RecordSource]:
    sources = record_sources()
    unknown = sorted(set(names) - sources.keys())
    if unknown:
        raise SystemExit(f"no CI configuration is named {', '.join(unknown)}")
    return {name: sources[name] for name in names} if names else sources


async def main(names: Sequence[str]) -> None:
    sources = chosen_sources(names)
    for source in sources.values():
        await source.rewrite()
    print(f"wrote CI-mode records for {len(sources)} topologies beside their code")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", metavar="NAME")
    asyncio.run(main(parser.parse_args().names))
