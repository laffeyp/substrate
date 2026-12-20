# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The research sweep with stand-in Responders and three documents, and its record's folder."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import Document, ResearchSweep

RECORDS = Path(__file__).parent / "records"
QUESTION = "what is 40 plus 2?"
DOCUMENTS = (
    Document("doc_a", "The answer to 40 plus 2 is 42, per the arithmetic table."),
    Document("doc_b", "42 is the sum of 40 and 2."),
    Document("doc_c", "See doc_a for the sum of 40 and 2."),
)
STAND_IN_READER = DeterministicResponder(seed=21)
STAND_IN_CRITIC = DeterministicResponder(seed=22)
STAND_IN_SYNTHESIZER = DeterministicResponder(seed=23)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    sweep = ResearchSweep(
        QUESTION,
        DOCUMENTS,
        reader=STAND_IN_READER,
        critic=STAND_IN_CRITIC,
        synthesizer=STAND_IN_SYNTHESIZER,
        prompts=prompt_environment("example_topologies.research_sweep"),
        deterministic=True,
    )
    return await sweep.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
