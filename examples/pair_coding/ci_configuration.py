# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pair coding with stand-ins for its two models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import PairCoding

RECORDS = Path(__file__).parent / "records"

DRIVER = DeterministicResponder(seed=1)
NAVIGATOR = DeterministicResponder(seed=2)
CODE = ("def solve():\n", "    return 42\n")


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pair = PairCoding(
        "write solve()",
        driver=DRIVER,
        navigator=NAVIGATOR,
        prompts=prompt_environment("examples.pair_coding"),
        deterministic=True,
    )
    return await pair.run(record_root, **options)


async def given_code(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pair = PairCoding(
        "write solve()",
        driver=DRIVER,
        navigator=NAVIGATOR,
        prompts=prompt_environment("examples.pair_coding"),
        code=CODE,
        deterministic=True,
    )
    return await pair.run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "given_code": given_code}
