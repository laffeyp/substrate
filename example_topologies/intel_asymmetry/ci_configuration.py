# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The two analysts as stand-ins that call no model, and the place of their record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import IntelAsymmetry

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment(
    "example_topologies.intel_asymmetry", "example_topologies.conversation"
)
ANSWERS = ["ASSESSMENT: offensive CONFIDENCE: 60%", "ASSESSMENT: routine CONFIDENCE: 75%"]
STAND_INS = (
    DeterministicResponder(seed=0, menu=ANSWERS),
    DeterministicResponder(seed=1, menu=ANSWERS),
)


def ci_mode_topology() -> IntelAsymmetry:
    return IntelAsymmetry(*STAND_INS, prompts=PROMPTS, deterministic=True)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
