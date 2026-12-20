# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the coding flow, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import run_example, run_flags

from .ci_configuration import TASK, ci_responders, walkthrough_responders
from .topology import CodingFlow


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.candidates < 1:
        parser.error(f"--candidates must be >= 1, got {arguments.candidates}")
    models = arguments.model
    flow = CodingFlow(
        TASK,
        responders=(
            ci_responders(TASK, arguments.candidates)
            if models is None
            else walkthrough_responders(models)
        ),
        n=arguments.candidates,
        max_rounds=arguments.rounds,
        timeout=arguments.timeout,
        deterministic=models is None,
    )
    return run_example(flow.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.coding_flow",
        description=(
            "Models write a small program in two files. A gate runs ruff, mypy and pytest on each "
            "candidate, and a round that fails is corrected by the next."
        ),
        parents=[run_flags()],
    )
    parser.add_argument(
        "--model",
        nargs="+",
        help="the Ollama models that write, each a candidate in turn; stand-ins if left out",
    )
    parser.add_argument(
        "--candidates", type=int, default=3, help="how many candidates a round has; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=2, help="how many rounds there are at most; %(default)s"
    )
    parser.add_argument(
        "--timeout", type=float, default=60.0, help="the most seconds the gate may take"
    )
    return parser
