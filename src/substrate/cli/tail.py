# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate tail` (F-CLI-5)."""

from __future__ import annotations

import sys
from typing import Any

import click

from substrate.kernel.kinds import RUN_FINALISED
from substrate.kernel.log.live import attach
from substrate.kernel.log.record_reader import read_record

from . import main
from ._common import (
    EXIT_SIGINT,
    _format_event_line,
    _producer_label,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--kind", "kinds", default=None, help="comma-separated kinds (AND with others)")
@click.option("--producer", "producer", default=None, help="producer kind prefix or full reference")
@click.option("--since", "since", type=int, default=None, help="only seq >= this")
@click.option("--format", "fmt", type=click.Choice(["aligned", "jsonl"]), default="aligned")
@click.option("--follow/--no-follow", default=False, help="stay attached past current end")
@click.option(
    "--until-finalised",
    "until_finalised",
    is_flag=True,
    default=False,
    help="with --follow, stop after the next RunFinalised",
)
def tail(
    root: str,
    kinds: str | None,
    producer: str | None,
    since: int | None,
    fmt: str,
    follow: bool,
    until_finalised: bool,
) -> None:
    """Stream events from a live or closed record (F-CLI-5). Filters compose with AND."""
    import json as _json

    kind_set = set(kinds.split(",")) if kinds else None

    def _passes(envelope: dict[str, Any]) -> bool:
        if kind_set is not None and str(envelope.get("kind")) not in kind_set:
            return False
        if since is not None and int(envelope.get("seq", -1)) < since:
            return False
        if producer is not None:
            reference = envelope.get("producer")
            if not isinstance(reference, dict):
                return False
            label = _producer_label(reference)  # "kind[instance]"
            kind = str(reference.get("kind", ""))
            # design §5.2 / F-CLI-5: `--producer` accepts a KIND PREFIX (matches all
            # instances) OR a full producer reference. A full reference matches exactly; otherwise the
            # arg is a prefix of the kind.
            if not (label == producer or kind == producer or kind.startswith(producer)):
                return False
        return True

    def _emit(envelope: dict[str, Any]) -> None:
        if not _passes(envelope):
            return
        if fmt == "jsonl":
            click.echo(_json.dumps(envelope, sort_keys=True, separators=(",", ":")))
        else:
            click.echo(_format_event_line(envelope))

    if follow:
        live = attach(root)
        try:
            for envelope in live.follow(
                until=(lambda envelope: envelope.get("kind") == RUN_FINALISED)
                if until_finalised
                else None
            ):
                _emit(envelope)
        except KeyboardInterrupt:
            sys.exit(EXIT_SIGINT)
    else:
        for envelope in read_record(root):
            _emit(envelope)
