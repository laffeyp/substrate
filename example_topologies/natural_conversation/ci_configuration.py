# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The natural conversation of two stand-ins, with its instruments and bare, and its records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import NaturalConversation, three_instruments

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment(
    "example_topologies.natural_conversation", "example_topologies.conversation"
)
STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))
INSTRUMENT_STAND_IN = DeterministicResponder(seed=999)


def ci_mode_topology() -> NaturalConversation:
    return NaturalConversation(
        *STAND_INS,
        prompts=PROMPTS,
        deterministic=True,
        instruments=three_instruments(INSTRUMENT_STAND_IN, prompts=PROMPTS, deterministic=True),
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


def bare_topology() -> NaturalConversation:
    return NaturalConversation(*STAND_INS, prompts=PROMPTS, deterministic=True)


async def bare(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await bare_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "bare": bare}
