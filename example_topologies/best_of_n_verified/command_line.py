# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of best-of-N verified, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder

from .ci_configuration import TASK, has_answer_six, stand_in_drafter
from .topology import BestOfNVerified
from .verification import verify_by_check, verify_by_model


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.best_of_n_verified",
        description=(
            "Drafts several answers to a task and verifies each, until one passes. A model given "
            "with --model drafts and verifies; the stand-in is checked for the figure 6."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--task", default=TASK, help="what to answer; %(default)s")
    parser.add_argument(
        "--candidates", type=int, default=3, help="how many drafts a round has; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=2, help="how many rounds there are at most; %(default)s"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("example_topologies.best_of_n_verified")
    drafter, verify = stand_in_drafter(), verify_by_check(has_answer_six)
    if arguments.model is not None:
        drafter = model_responder(arguments.model)
        verify = verify_by_model(model_responder(arguments.model), prompts)
    try:
        best = BestOfNVerified(
            arguments.task,
            drafter=drafter,
            verify=verify,
            prompts=prompts,
            n=arguments.candidates,
            max_rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(best.run(arguments.root))
