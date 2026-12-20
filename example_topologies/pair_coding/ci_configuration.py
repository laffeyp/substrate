# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pair coding with stand-ins for its two models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import PairCoding

RECORDS = Path(__file__).parent / "records"

DRIVER = DeterministicResponder(seed=1)
NAVIGATOR = DeterministicResponder(seed=2)
CODE = ("def solve():\n", "    return 42\n")


def ci_mode_topology() -> PairCoding:
    return PairCoding(
        "write solve()",
        driver=DRIVER,
        navigator=NAVIGATOR,
        prompts=prompt_environment("example_topologies.pair_coding"),
        deterministic=True,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


def given_code_topology() -> PairCoding:
    return PairCoding(
        "write solve()",
        driver=DRIVER,
        navigator=NAVIGATOR,
        prompts=prompt_environment("example_topologies.pair_coding"),
        code=CODE,
        deterministic=True,
    )


async def given_code(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await given_code_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "given_code": given_code}
