# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate narrate`, which tells a run record as prose or prints its summary."""

from __future__ import annotations

import click

from substrate.record.projections.narration import (
    NarrationSummary,
    narrate as narrate_record,
    narration_summary,
)
from substrate.record.record_reader import read_record

from .utils import FAILURE_KINDS, console


def _count_failures(summary: NarrationSummary) -> int:
    return (
        summary.producers_failed
        + summary.input_build_failures
        + summary.predicate_quarantines
        + summary.invalid_emissions
    )


def _headline(summary: NarrationSummary) -> str:
    failures = _count_failures(summary)
    if not summary.finalised:
        return "Run NOT finalised (incomplete record)"
    if failures:
        return f"Run finalised WITH {failures} FAILURE{'S' if failures != 1 else ''}"
    if summary.final_reason:
        return f"Run finalised ({summary.final_reason})"
    return "Run finalised"


def _print_summary(summary: NarrationSummary) -> None:
    click.echo(f"{_headline(summary)}: {summary.total_events} events.")
    click.echo(
        f"  producers: {summary.producers_started} started, "
        f"{summary.producers_completed} completed, "
        f"{summary.producers_cancelled} cancelled, {summary.producers_failed} failed"
    )
    if _count_failures(summary):
        click.echo(
            f"  failures: {summary.producers_failed} ProducerFailed, "
            f"{summary.input_build_failures} InputBuildFailed, "
            f"{summary.predicate_quarantines} PredicateQuarantined, "
            f"{summary.invalid_emissions} ProducerEmittedInvalidEvent (read the record)"
        )
    if summary.application_events:
        counts = sorted(summary.application_events.items())
        click.echo(f"  work: {', '.join(f'{kind}={count}' for kind, count in counts)}")


def _print_story(root: str, *, lifecycle: bool) -> None:
    failures = 0
    for line in narrate_record(read_record(root), lifecycle=lifecycle):
        click.echo(f"seq {line.seq:>5}  {line.text}")
        failures += line.kind in FAILURE_KINDS
    if failures:
        console.print(
            f"[warning] {failures} authoring failure(s) above "
            f"-- run `substrate narrate {root} --summary` for the tally"
        )


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--lifecycle",
    is_flag=True,
    help="also tell when each Producer started and completed, and each injection",
)
@click.option(
    "--summary", is_flag=True, help="print the counts and how the run ended, not each event"
)
def narrate(*, root: str, lifecycle: bool, summary: bool) -> None:
    """Tell a record in prose, one line for an event, each with its seq.

    The lines give the application's events, what started each Producer, every failure, and how
    the run ended."""
    if summary:
        _print_summary(narration_summary(read_record(root)))
    else:
        _print_story(root, lifecycle=lifecycle)
