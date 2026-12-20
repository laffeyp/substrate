# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of code evolution, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import run_example, run_flags
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import MUTATOR, TASK
from .selection import Selection
from .topology import CodeEvolution


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("example_topologies.code_evolution")
    try:
        selection = Selection(
            max_generations=arguments.generations,
            elite_size=arguments.elite_size,
            patience=arguments.patience,
        )
        evolution = CodeEvolution(
            TASK,
            responders=_responders(arguments.model),
            prompts=prompts,
            selection=selection,
            candidates=arguments.candidates,
            timeout=arguments.timeout,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(evolution.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.code_evolution",
        description="A model improves a program over generations; a gate and a cost judge it.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "--model",
        nargs="+",
        help="the Ollama models that write, each a candidate in turn; a stand-in if left out",
    )
    parser.add_argument(
        "--timeout", type=float, default=60.0, help="the most seconds the gate may take"
    )
    parser.add_argument("--generations", type=int, default=4, help="the most generations there are")
    parser.add_argument("--candidates", type=int, default=4, help="the programs of a generation")
    parser.add_argument(
        "--elite-size", type=int, default=2, help="how many programs the next ones start from"
    )
    parser.add_argument(
        "--patience", type=int, default=3, help="how many generations may pass without progress"
    )
    return parser


def _responders(models: Sequence[str] | None) -> list[Responder]:
    if models is None:
        return [MUTATOR]
    return [model_responder(model, temperature=0.8, max_tokens=4096) for model in models]
