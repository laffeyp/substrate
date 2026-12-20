# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The calculator's tool loop with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.ensemble_responder import EnsembleResponder
from substrate_language_models.model_call import Responder
from substrate.topology.runtime import RunOptions
from substrate_tools.calculator import CALCULATOR

from .model_step import model_step
from .script import scripted_step
from .topology import ToolLoop

RECORDS = Path(__file__).parent / "records"

TASK = "Use the tools to work out (2 + 3) * 4."
_REPLIES = (
    '{"name": "add", "arguments": {"a": 2, "b": 3}}',
    '{"name": "mul", "arguments": {"a": 5, "b": 4}}',
    "20",
)


def scripted_model() -> Responder:
    return EnsembleResponder([DeterministicResponder(menu=[reply]) for reply in _REPLIES])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    step = model_step(scripted_model(), CALCULATOR, TASK)
    return await ToolLoop(model_step=step, tools=CALCULATOR).run(record_root, **options)


async def scripted(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    loop = ToolLoop(model_step=scripted_step(), tools=CALCULATOR)
    return await loop.run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "scripted": scripted}
