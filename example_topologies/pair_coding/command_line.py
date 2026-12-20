# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of pair coding, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import DRIVER, NAVIGATOR
from .topology import PairCoding


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("example_topologies.pair_coding")
    driver, navigator = _responders(arguments.model)
    try:
        pair = PairCoding(
            arguments.task,
            driver=driver,
            navigator=navigator,
            prompts=prompts,
            chunks=arguments.chunks,
            file_path=arguments.file,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(pair.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.pair_coding",
        description="A driver writes a program in parts, and a navigator comments on each.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--task", default="write a function to validate an email", help="what the program does"
    )
    parser.add_argument("--chunks", type=int, default=3, help="how many parts the driver writes")
    parser.add_argument("--file", default="solution.py", help="the name of the program's file")
    return parser


def _responders(model: str | None) -> tuple[Responder, Responder]:
    if model is None:
        return DRIVER, NAVIGATOR
    responder = model_responder(model)
    return responder, responder
