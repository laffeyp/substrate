# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate tail`, which prints a record's events, filtered, and can follow it live."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from typing import Any

import click
import msgspec

from substrate.event import Event, ProducerRef
from substrate.event.kinds import RUN_FINALISED
from substrate.record.live import attach
from substrate.record.record_reader import read_record

from .utils import EXIT_SIGINT, format_event_line, producer_label


def _aligned_line(frame: dict[str, Any]) -> str:
    return format_event_line(msgspec.convert(frame, Event))


def _json_line(frame: dict[str, Any]) -> str:
    return json.dumps(frame, sort_keys=True, separators=(",", ":"))


_LINE_FORMATS: dict[str, Callable[[dict[str, Any]], str]] = {
    "aligned": _aligned_line,
    "jsonl": _json_line,
}


def _is_run_finalised(frame: dict[str, Any]) -> bool:
    return bool(frame["kind"] == RUN_FINALISED)


def _is_from(producer: ProducerRef | None, wanted: str) -> bool:
    return producer is not None and (
        producer.kind.startswith(wanted) or producer_label(producer) == wanted
    )


def _is_wanted(
    event: Event, kinds: frozenset[str] | None, producer: str | None, since: int | None
) -> bool:
    if kinds is not None and event.kind not in kinds:
        return False
    if since is not None and event.seq < since:
        return False
    return producer is None or _is_from(event.producer, producer)


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--kind", "kinds", default=None, help="comma-separated kinds (AND with others)")
@click.option("--producer", default=None, help="producer kind prefix or full reference")
@click.option("--since", type=int, default=None, help="only seq >= this")
@click.option("--format", "line_format", type=click.Choice(list(_LINE_FORMATS)), default="aligned")
@click.option("--follow/--no-follow", default=False, help="stay attached past current end")
@click.option(
    "--until-finalised", is_flag=True, help="with --follow, stop after the next RunFinalised"
)
def tail(
    *,
    root: str,
    kinds: str | None,
    producer: str | None,
    since: int | None,
    line_format: str,
    follow: bool,
    until_finalised: bool,
) -> None:
    """Print the events of a live or closed record. An event is printed if every filter takes it."""
    wanted_kinds = frozenset(kinds.split(",")) if kinds else None
    until = _is_run_finalised if until_finalised else None
    frames = attach(root).follow(until=until) if follow else read_record(root)
    try:
        for frame in frames:
            if _is_wanted(msgspec.convert(frame, Event), wanted_kinds, producer, since):
                click.echo(_LINE_FORMATS[line_format](frame))
    except KeyboardInterrupt:
        sys.exit(EXIT_SIGINT)
