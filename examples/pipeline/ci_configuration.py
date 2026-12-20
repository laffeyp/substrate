# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The pipeline with a stand-in Responder and three faulty rows, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import Initial, RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import OPERATOR, Faults, OperatorOverride, Pipeline

RECORDS = Path(__file__).parent / "records"
ROWS = ("alpha", "beta", "gamma", "delta")
FAULTS = Faults(once=1, always=2, malformed=3)
OVERRIDE = OperatorOverride(row=2, note="operator approved manual recovery")


def stand_in_transformer() -> Responder:
    return DeterministicResponder(seed=0)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pipeline = Pipeline(ROWS, transformer=stand_in_transformer(), faults=FAULTS, deterministic=True)
    await pipeline.run(record_root, persistent=True, **options)
    return await pipeline.resume(record_root, Initial(OPERATOR, OVERRIDE), **options)


RUNS = {"ci_mode": ci_mode}
