# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Recursive decomposition with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import RecursiveDecomposition

RECORDS = Path(__file__).parent / "records"

SOLVER = DeterministicResponder(seed=3)


def ci_mode_topology() -> RecursiveDecomposition:
    return RecursiveDecomposition(
        "build a feature",
        solver=SOLVER,
        prompts=prompt_environment("example_topologies.recursive_decomposition"),
        depth=2,
        fanout=2,
        deterministic=True,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
