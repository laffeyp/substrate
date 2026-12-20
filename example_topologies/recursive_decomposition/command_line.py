# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of recursive decomposition, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder

from .ci_configuration import SOLVER
from .topology import RecursiveDecomposition


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    model = arguments.model
    solver = SOLVER if model is None else model_responder(model)
    prompts = prompt_environment("example_topologies.recursive_decomposition")
    try:
        decomposition = RecursiveDecomposition(
            arguments.task,
            solver=solver,
            prompts=prompts,
            depth=arguments.depth,
            fanout=arguments.fanout,
            depth_budget=arguments.depth_budget,
            deterministic=model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(decomposition.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.recursive_decomposition",
        description="A task is cut into subtasks until each is small enough to solve.",
        parents=[model_flags()],
    )
    parser.add_argument("--task", default="build an auth feature", help="the task to cut up")
    parser.add_argument("--depth", type=int, default=2, help="the depth at which one is solved")
    parser.add_argument("--fanout", type=int, default=2, help="how many parts a task is cut into")
    parser.add_argument(
        "--depth-budget", type=int, default=4, help="the depth past which none is started"
    )
    return parser
