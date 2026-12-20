# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the calculator's tool loop, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder
from substrate_tools.calculator import CALCULATOR
from substrate.topologies.tool_loop.model_step import model_step

from .ci_configuration import TASK, scripted_model
from .topology import ToolLoop


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    model = scripted_model() if arguments.model is None else model_responder(arguments.model)
    try:
        loop = ToolLoop(
            model_step(model, CALCULATOR, arguments.task),
            max_steps=arguments.max_steps,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(loop.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.tool_loop",
        description="A model works out a sum with the tools of a calculator.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--task", default=TASK, help="what the model is asked; the stand-in knows only the default"
    )
    parser.add_argument("--max-steps", type=int, default=4, help="the most tool calls there are")
    return parser
