# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Recursive decomposition with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import RecursiveDecomposition

RECORDS = Path(__file__).parent / "records"

SOLVER = DeterministicResponder(seed=3)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    decomposition = RecursiveDecomposition(
        "build a feature",
        solver=SOLVER,
        prompts=prompt_environment("examples.recursive_decomposition"),
        depth=2,
        fanout=2,
        deterministic=True,
    )
    return await decomposition.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
