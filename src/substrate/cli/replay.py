# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate replay`, which replays a run record at a chosen level and checks it."""

from __future__ import annotations

import sys
from typing import get_args

import click

from substrate.record.projections.divergence import first_divergence
from substrate.record.replay import ReplayLevel, ReplayResult, replay as replay_record

from .utils import EXIT_FAILED, console


def _print_divergence(root: str, other_root: str) -> None:
    divergence = first_divergence(root, other_root)
    if divergence is None:
        click.echo("equivalent under D-8 (no divergence)")
    else:
        click.echo(f"first divergence at index {divergence.index} (seq={divergence.seq})")


def _print_mismatches(result: ReplayResult) -> None:
    count = len(result.mismatches)
    console.print(f"[FAIL] level {result.level}: {count} input-hash mismatch(es)")
    for mismatch in result.mismatches:
        console.print(
            f"  seq={mismatch.seq} trigger={mismatch.trigger_id} recorded={mismatch.recorded}"
        )


def _print_success(result: ReplayResult) -> None:
    if result.level == "3a":
        click.echo("[OK] Level 3(a) preconditions verified (re-execution NOT performed).")
    else:
        click.echo(f"[OK] Level {result.level} replay successful.")
    click.echo(f"Frames replayed: {result.frame_count}")
    if result.level != "1":
        click.echo(f"Decisions verified: {result.decisions_verified} (all inputs verified by hash)")


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--level", type=click.Choice(get_args(ReplayLevel)), default="1")
@click.option(
    "--diff",
    "other_root",
    type=click.Path(exists=True),
    default=None,
    help="the first event where another record differs",
)
def replay(*, root: str, level: ReplayLevel, other_root: str | None) -> None:
    """Check a record by replaying it.

    Level 1 counts its events; 2 also checks the hash of every input; 3a also checks that the
    run could be done again; 3b is deferred. Exit: 0 the level holds, 1 it fails, is refused or
    is deferred."""
    if other_root is not None:
        _print_divergence(root, other_root)
        return
    try:
        result = replay_record(root, level=level)
    except NotImplementedError as error:
        console.print(f"[deferred] {error}")
        sys.exit(EXIT_FAILED)
    if result.mismatches:
        _print_mismatches(result)
        sys.exit(EXIT_FAILED)
    if result.preconditions_ok is False:
        console.print(f"[FAIL] Level 3(a) refused: {result.refusal_reason}")
        sys.exit(EXIT_FAILED)
    _print_success(result)
