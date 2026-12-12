# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate handoff`."""

from __future__ import annotations

from pathlib import Path

import click

from substrate.kernel.log.record_reader import read_record
from substrate.session.handoff import handoff_calls
from . import main
from ._common import (
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True, file_okay=False))
def handoff(root: str) -> None:
    """Topology calls per turn of a session record (delegate, review, build), with each turn's
    handoff position and model (session vocabulary § Y.3). Read-only."""
    import json as _json

    rows = handoff_calls(read_record(Path(root), resolve_blobs=True))
    for row in rows:
        click.echo(_json.dumps(row, separators=(",", ":")))
    if rows:
        total = sum(r["calls"] for r in rows)
        _err.print(f"{total} topology calls in {len(rows)} turns ({total / len(rows):.2f} a turn)")
