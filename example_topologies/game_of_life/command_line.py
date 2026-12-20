# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the Game of Life, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import run_example, run_flags

from .grid import blinker, glider
from .topology import GameOfLife

PATTERNS = {"blinker": blinker, "glider": glider}


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.game_of_life",
        description="Runs Conway's Game of Life and records every generation.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "--pattern", choices=PATTERNS, default="blinker", help="the first grid; %(default)s"
    )
    parser.add_argument(
        "--size",
        nargs=2,
        type=int,
        default=(),
        metavar=("ROWS", "COLS"),
        help="the size of the grid; 5 5 for the blinker and 7 7 for the glider if left out",
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=2,
        help="how many generations follow the first grid; %(default)s",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        game = GameOfLife(PATTERNS[arguments.pattern](*arguments.size), arguments.generations)
    except ValueError as error:
        parser.error(str(error))
    return run_example(game.run(arguments.root))
