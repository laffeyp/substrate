# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The debate between two stand-ins that call no model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import Debate

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment("examples.debate", "examples.conversation")
STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    debate = Debate(*STAND_INS, prompts=PROMPTS, deterministic=True)
    return await debate.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
