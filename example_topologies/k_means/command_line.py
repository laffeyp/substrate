# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of k-means, the file of its points, and its run from the command line."""

from __future__ import annotations

import csv
from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import run_example, run_flags

from .ci_configuration import POINTS
from .lloyd import Point
from .topology import KMeans


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.k_means",
        description="Divides points into clusters and records every round.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "--points",
        type=Path,
        metavar="FILE",
        help="a CSV file with the coordinates of one point on each line; nine points if left out",
    )
    parser.add_argument(
        "--clusters", type=int, default=3, help="how many clusters to make; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=300, help="the most rounds to take; %(default)s"
    )
    return parser


def _read_points(path: Path) -> tuple[Point, ...]:
    with path.open(newline="", encoding="utf-8") as file:
        return tuple(tuple(map(float, row)) for row in csv.reader(file) if row)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        points = POINTS if arguments.points is None else _read_points(arguments.points)
        clustering = KMeans(points, arguments.clusters, arguments.rounds)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    return run_example(clustering.run(arguments.root))
