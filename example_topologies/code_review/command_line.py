# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of a code review, the file it reads, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder

from .ci_configuration import CODE, stand_in_judge, stand_in_reviewers
from .topology import DEFAULT_ROLES, CodeReview


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        code = CODE if arguments.file is None else arguments.file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"{arguments.file} cannot be read: {error}")
    reviewers, judge = stand_in_reviewers(), stand_in_judge()
    if arguments.model is not None:
        reviewers = {role: model_responder(arguments.model) for role in reviewers}
        judge = model_responder(arguments.model)
    review = CodeReview(
        code,
        responders=reviewers,
        judge=judge,
        roles=tuple(arguments.roles),
        quorum=min(arguments.quorum, len(arguments.roles)),
        slow_roles=frozenset(arguments.slow_roles),
        linger_seconds=arguments.linger,
        deterministic=arguments.model is None,
    )
    return run_example(review.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.code_review",
        description="Has one reviewer for each role read a file, and a judge.",
        parents=[review_flags()],
    )
    parser.add_argument(
        "file", nargs="?", type=Path, help="the file to review; a function that fails if left out"
    )
    return parser


def review_flags() -> ArgumentParser:
    parser = ArgumentParser(add_help=False, parents=[model_flags()])
    parser.add_argument(
        "--roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=DEFAULT_ROLES,
        help="who reviews; all five if left out",
    )
    parser.add_argument(
        "--slow-roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=(),
        help="the reviewers that wait before they read",
    )
    parser.add_argument(
        "--linger",
        type=float,
        default=0.0,
        help="seconds the slow reviewers wait; %(default)s",
    )
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many critiques start the judge, at most one for each role; %(default)s",
    )
    return parser
