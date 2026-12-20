# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate inspect`, which queries a run record's causes and events, or diffs two."""

from __future__ import annotations

import sys

import click
import msgspec

from substrate.event import Event
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.provenance import (
    decisions_between,
    explain_producer,
    trace_ancestry,
)
from substrate.record.record_reader import read_record

from .utils import EXIT_CONFIG, console, format_event_line


def _print_divergence(root: str, other_root: str) -> None:
    divergence = first_divergence(root, other_root)
    if divergence is None:
        click.echo("equivalent under D-8 (no divergence)")
        return
    click.echo(f"first divergence at index {divergence.index} (seq={divergence.seq}):")
    click.echo(f"  a: kind={divergence.kind_a} hash={divergence.hash_a}")
    click.echo(f"  b: kind={divergence.kind_b} hash={divergence.hash_b}")


def _print_ancestry(root: str, producer: str) -> None:
    for step in trace_ancestry(root, producer):
        trigger = f" (trigger={step.trigger_id})" if step.trigger_id else ""
        click.echo(
            f"{step.kind}[{step.instance}]  caused_by {step.cause} at seq={step.at_seq}{trigger}"
        )


def _print_cause(root: str, producer: str) -> None:
    explanation = explain_producer(root, producer)
    click.echo(f"producer={explanation.kind}[{explanation.instance}]")
    click.echo(f"parent={explanation.parent}")
    click.echo("caused_by:")
    click.echo(f"  seq={explanation.at_seq}  {explanation.cause}")
    click.echo(f"    trigger={explanation.trigger_id}")
    click.echo(f"    firing_key={explanation.firing_key}")
    click.echo(f"    input_sha256={explanation.input_sha256}")


def _print_decisions(root: str, first: int, last: int) -> None:
    for event in decisions_between(root, first, last):
        click.echo(f"seq={event.seq:<5} {event.kind}")


def _print_event(root: str, seq: int) -> None:
    frame = next((frame for frame in read_record(root) if frame["seq"] == seq), None)
    if frame is None:
        raise click.ClickException(f"no event at seq {seq}")
    click.echo(format_event_line(msgspec.convert(frame, Event)))


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--producer", default=None, help="a producer ref kind[instance]")
@click.option("--why", is_flag=True, help="proximate cause (one firing / RunStarted)")
@click.option("--ancestry", is_flag=True, help="full causal chain to RunStarted")
@click.option("--seq", type=int, default=None, help="the event at seq N")
@click.option("--between", nargs=2, type=int, default=None, help="substrate.* in [A,B]")
@click.option(
    "--diff",
    "other_root",
    type=click.Path(exists=True),
    default=None,
    help="the first event where another record differs",
)
def inspect(
    *,
    root: str,
    producer: str | None,
    why: bool,
    ancestry: bool,
    seq: int | None,
    between: tuple[int, int] | None,
    other_root: str | None,
) -> None:
    """Ask a record one question: what caused a Producer, what happened at a seq or between two,
    or where another record differs. Every answer cites seq numbers."""
    try:
        if other_root is not None:
            _print_divergence(root, other_root)
        elif producer is not None and ancestry:
            _print_ancestry(root, producer)
        elif producer is not None and why:
            _print_cause(root, producer)
        elif between is not None:
            _print_decisions(root, *between)
        elif seq is not None:
            _print_event(root, seq)
        else:
            raise click.ClickException(
                "inspect needs one of --why/--ancestry/--seq/--between/--diff"
            )
    except (ProducerNotFoundError, SequenceOutOfRangeError) as error:
        console.print(f"[config] {error}")
        sys.exit(EXIT_CONFIG)
