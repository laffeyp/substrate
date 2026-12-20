# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code synthesis with a stand-in writer, and the folder of its two records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import CodeSynthesis
from .writing import model_writing

RECORDS = Path(__file__).parent / "records"
TASK = "two functions: add(a,b) returning a+b, and mul(a,b) returning a*b"
CODE = "def add(a, b):\n    return a + b\ndef mul(a, b):\n    return a * b\n"


def stand_in_writer() -> Responder:
    return DeterministicResponder(menu=[CODE])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    synthesis = CodeSynthesis(
        model_writing(
            TASK,
            writer=stand_in_writer(),
            prompts=prompt_environment("example_topologies.code_synthesis"),
            deterministic=True,
        ),
        inner_record=record_root.with_name("ci_mode_inner.record"),
    )
    return await synthesis.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
