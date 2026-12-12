# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate narrate`."""

from __future__ import annotations

import click

from substrate.kernel.log.record_reader import read_record
from substrate.record_views.narration import narrate as _narrate, narration_summary

from . import main
from ._common import (
    _FAILURE_KINDS,
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--lifecycle",
    is_flag=True,
    help="include the producer-lifecycle bracketing (Started/Completed/Injection) beats",
)
@click.option(
    "--summary",
    is_flag=True,
    help="emit a one-paragraph digest (counts + finalisation) instead of per-event prose",
)
def narrate(root: str, lifecycle: bool, summary: bool) -> None:
    """Narrate a record as a legible prose account — the plot of the run (Wave 14).

    A read-only projection over the log (no run, no network): the substrate.* causal beats
    in prose (a TriggerFired as "starts X", terminations, finalisation, and every authoring
    failure) interleaved with the application events (the work). Lifecycle bracketing is
    suppressed by default; --lifecycle restores the every-frame account. Every line cites a
    seq. --summary prints a digest instead."""
    if summary:
        s = narration_summary(read_record(root))
        fails = (
            s.producers_failed
            + s.input_build_failures
            + s.predicate_quarantines
            + s.invalid_emissions
        )
        # The HEADER must answer "did my run work?" at a glance (review #26): a finalised run
        # with failures is NOT a green run — say so on line 1, not line 3 ("finalised" alone
        # reads green and buries the alarm). This closes the #19 "finalised != worked" thread
        # in the layer best positioned to answer it.
        if not s.finalised:
            head = "Run NOT finalised (incomplete record)"
        elif fails:
            head = f"Run finalised WITH {fails} FAILURE{'S' if fails != 1 else ''}"
        elif s.final_reason:
            head = f"Run finalised ({s.final_reason})"
        else:
            head = "Run finalised"
        click.echo(f"{head}: {s.total_events} events.")
        click.echo(
            f"  producers: {s.producers_started} started, {s.producers_completed} completed, "
            f"{s.producers_cancelled} cancelled, {s.producers_failed} failed"
        )
        if fails:
            click.echo(
                f"  failures: {s.producers_failed} ProducerFailed, "
                f"{s.input_build_failures} InputBuildFailed, "
                f"{s.predicate_quarantines} PredicateQuarantined, "
                f"{s.invalid_emissions} ProducerEmittedInvalidEvent (read the record)"
            )
        if s.application_events:
            work = ", ".join(f"{k}={n}" for k, n in sorted(s.application_events.items()))
            click.echo(f"  work: {work}")
        return
    # Default mode: stream the plot, tallying authoring-failure beats so a long run's failures
    # (which can scroll past inline) get a footer pointing at the digest (review #26, optional).
    fail_lines = 0
    for line in _narrate(read_record(root), lifecycle=lifecycle):
        click.echo(f"seq {line.seq:>5}  {line.text}")
        if line.kind in _FAILURE_KINDS:
            fail_lines += 1
    if fail_lines:
        _err.print(
            f"[warning] {fail_lines} authoring failure(s) above "
            f"-- run `substrate narrate {root} --summary` for the tally"
        )
