# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the fan-out review, the changes it asks git for, and its run."""

from __future__ import annotations

import os
import subprocess
from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder

from substrate.topologies.code_review import DEFAULT_ROLES

from .ci_configuration import stand_in_judge, stand_in_reviewers
from .topology import FanoutReview, ReviewSubject

MAX_DIFF_CHARS = 24_000
DEFAULT_COMMIT = "HEAD~1"


def _new_files(repository: Path) -> list[str]:
    command = ["git", "-C", str(repository), "ls-files", "--others", "--exclude-standard", "-z"]
    listed = subprocess.run(command, capture_output=True, check=True).stdout
    return [os.fsdecode(name) for name in listed.split(b"\0") if name]


def _diff(repository: Path, ref: str) -> str:
    command = ["git", "-C", str(repository), "diff", ref]
    return subprocess.run(
        command, capture_output=True, text=True, errors="replace", check=True
    ).stdout


def _new_file_diff(repository: Path, name: str) -> str:
    command = ["git", "-C", str(repository), "diff", "--no-index", "--", "/dev/null", name]
    return subprocess.run(
        command, capture_output=True, text=True, errors="replace", check=False
    ).stdout


def changed_files(repository: Path, ref: str = DEFAULT_COMMIT) -> str:
    diffs = [_diff(repository, ref)]
    diffs += [_new_file_diff(repository, name) for name in _new_files(repository)]
    changes = "\n".join(diff for diff in diffs if diff).strip()
    if not changes:
        return f"(no changes between {ref} and the working tree in {repository}, and no new files)"
    if len(changes) > MAX_DIFF_CHARS:
        note = f"[diff truncated at {MAX_DIFF_CHARS} chars — narrow the ref]"
        return f"{changes[:MAX_DIFF_CHARS]}\n\n{note}"
    return changes


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.fanout_review",
        description="Has one reviewer for each role read a repository's changes, and a judge.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--repository", type=Path, default=Path(), help="the git repository; this folder"
    )
    parser.add_argument(
        "--ref",
        default=DEFAULT_COMMIT,
        help="the commit the working tree is compared with; %(default)s",
    )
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


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    changes = changed_files(arguments.repository.expanduser(), arguments.ref)
    reviewers, judge = stand_in_reviewers(), stand_in_judge()
    if arguments.model is not None:
        reviewers = {role: model_responder(arguments.model) for role in reviewers}
        judge = model_responder(arguments.model)
    review = FanoutReview(
        ReviewSubject.of(arguments.ref, changes),
        reviewers=reviewers,
        judge=judge,
        roles=tuple(arguments.roles),
        quorum=arguments.quorum,
        slow_roles=frozenset(arguments.slow_roles),
        linger_seconds=arguments.linger,
        deterministic=arguments.model is None,
    )
    return run_example(review.run(arguments.root))
