# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the calculator's tool loop, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder
from substrate_tools.calculator import CALCULATOR

from .ci_configuration import TASK, scripted_model
from .model_step import model_step
from .topology import ToolLoop


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.max_steps < 1:
        parser.error(f"max_steps must be >= 1, got {arguments.max_steps}")
    model = scripted_model() if arguments.model is None else model_responder(arguments.model)
    loop = ToolLoop(
        model_step=model_step(model, CALCULATOR, arguments.task),
        tools=CALCULATOR,
        max_steps=arguments.max_steps,
        deterministic=arguments.model is None,
    )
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
